import logging
import os
import time
from pathlib import Path
from typing import Dict, List, Tuple

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import NumericType, StringType

from packages.shared.cleaning_models import (
    CleaningConfig,
    CleaningReport,
    QualitySnapshot,
)
from packages.shared.spark_manager import SparkManager

logger = logging.getLogger(__name__)


class DataCleaner:
    """PySpark-based automated data cleaning, schema standardization, and export engine."""

    def __init__(self, output_dir: str = "data/cleaned"):
        self.spark: SparkSession = SparkManager.get_session()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _compute_quality_snapshot(self, df: DataFrame) -> QualitySnapshot:
        """Compute completeness, uniqueness, and overall quality score in a single Spark pass."""
        row_count = df.count()
        col_count = len(df.columns)

        if row_count == 0 or col_count == 0:
            return QualitySnapshot(
                row_count=row_count,
                column_count=col_count,
                duplicate_rows=0,
                completeness_score=0.0,
                uniqueness_score=0.0,
                overall_score=0.0,
            )

        distinct_rows = df.dropDuplicates().count()
        duplicate_rows = row_count - distinct_rows
        uniqueness_score = round((distinct_rows / row_count) * 100.0, 2)

        # Single-pass null count aggregation across all columns
        null_exprs = [
            F.sum(F.when(F.col(f"`{c}`").isNull(), 1).otherwise(0)).alias(c)
            for c in df.columns
        ]
        null_row = df.agg(*null_exprs).collect()[0]
        total_nulls = sum(int(null_row[c] or 0) for c in df.columns)
        total_cells = row_count * col_count
        completeness_score = round(
            ((total_cells - total_nulls) / total_cells) * 100.0, 2
        )

        # Weighted overall score (60% completeness, 40% uniqueness — matches Milestone 6)
        overall_score = round(
            (0.6 * completeness_score) + (0.4 * uniqueness_score), 2
        )

        return QualitySnapshot(
            row_count=row_count,
            column_count=col_count,
            duplicate_rows=duplicate_rows,
            completeness_score=completeness_score,
            uniqueness_score=uniqueness_score,
            overall_score=overall_score,
        )

    def _drop_null_columns(
        self, df: DataFrame, config: CleaningConfig
    ) -> Tuple[DataFrame, List[str]]:
        """Drop 100%-null columns and optionally columns exceeding high_null_threshold."""
        row_count = df.count()
        if row_count == 0:
            return df, []

        null_exprs = [
            F.sum(F.when(F.col(f"`{c}`").isNull(), 1).otherwise(0)).alias(c)
            for c in df.columns
        ]
        null_row = df.agg(*null_exprs).collect()[0]

        cols_to_drop: List[str] = []
        for c in df.columns:
            null_pct = (int(null_row[c] or 0) / row_count) * 100.0
            if config.drop_all_null_columns and null_pct >= 100.0:
                cols_to_drop.append(c)
            elif (
                config.high_null_threshold is not None
                and null_pct >= config.high_null_threshold
            ):
                cols_to_drop.append(c)

        if cols_to_drop:
            df = df.drop(*cols_to_drop)
        return df, cols_to_drop

    def _impute_missing_values(
        self, df: DataFrame, config: CleaningConfig
    ) -> DataFrame:
        """Fill missing numeric and string values according to the configured strategy."""
        numeric_cols = [
            f.name for f in df.schema.fields if isinstance(f.dataType, NumericType)
        ]
        string_cols = [
            f.name for f in df.schema.fields if isinstance(f.dataType, StringType)
        ]

        # 1. Numeric imputation
        if numeric_cols and config.impute_numeric != "none":
            if config.impute_numeric == "zero":
                df = df.fillna(0, subset=numeric_cols)
            elif config.impute_numeric == "mean":
                mean_exprs = [F.mean(F.col(f"`{c}`")).alias(c) for c in numeric_cols]
                means = df.agg(*mean_exprs).collect()[0]
                fill_map = {
                    c: float(means[c]) if means[c] is not None else 0.0
                    for c in numeric_cols
                }
                df = df.fillna(fill_map)
            elif config.impute_numeric == "median":
                fill_map = {}
                for c in numeric_cols:
                    quantiles = df.approxQuantile(c, [0.5], 0.01)
                    fill_map[c] = float(quantiles[0]) if quantiles else 0.0
                df = df.fillna(fill_map)

        # 2. String imputation
        if string_cols and config.impute_string != "none":
            fill_val = "Unknown" if config.impute_string == "unknown" else ""
            df = df.fillna(fill_val, subset=string_cols)

        return df

    def _apply_column_mappings(
        self, df: DataFrame, mappings: Dict[str, str]
    ) -> Tuple[DataFrame, Dict[str, str]]:
        """Safely rename columns using confirmed mappings without creating duplicate names."""
        applied: Dict[str, str] = {}
        existing_cols = set(df.columns)

        for src, tgt in mappings.items():
            if src not in existing_cols or src == tgt:
                continue
            # Avoid overwriting an already existing column with the same target name
            if tgt in existing_cols:
                logger.warning(
                    "Skipping rename %s -> %s because target column already exists.",
                    src,
                    tgt,
                )
                continue
            df = df.withColumnRenamed(src, tgt)
            existing_cols.remove(src)
            existing_cols.add(tgt)
            applied[src] = tgt

        return df, applied

    def _export_dataframe(
        self, df: DataFrame, dataset_id: str, export_format: str
    ) -> str:
        """Export cleaned DataFrame to Parquet or CSV with Windows-safe fallback."""
        ext = "parquet" if export_format == "parquet" else "csv"
        spark_out_path = str(self.output_dir / f"{dataset_id}_cleaned.{ext}")

        try:
            if export_format == "parquet":
                df.write.mode("overwrite").parquet(spark_out_path)
            else:
                df.write.mode("overwrite").option("header", True).csv(spark_out_path)
            return os.path.abspath(spark_out_path)
        except Exception as exc:
            # Windows without winutils.exe commonly raises Hadoop native IO errors on write.
            logger.warning(
                "Spark native write failed (%s). Falling back to local file export.",
                exc,
            )
            pdf = df.toPandas()
            if export_format == "parquet":
                pdf.to_parquet(spark_out_path, index=False)
            else:
                pdf.to_csv(spark_out_path, index=False)
            return os.path.abspath(spark_out_path)

    def clean_dataset(
        self, dataset_id: str, file_path: str, config: CleaningConfig
    ) -> CleaningReport:
        """Run the full automated cleaning pipeline and return before/after quality metrics."""
        start_time = time.perf_counter()

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Source dataset file not found: {file_path}")

        logger.info("Loading dataset %s from %s for cleaning...", dataset_id, file_path)
        df = self.spark.read.csv(file_path, header=True, inferSchema=True)

        # 1. Baseline quality snapshot
        before_quality = self._compute_quality_snapshot(df)

        # 2. Deduplication
        if config.drop_duplicates:
            df = df.dropDuplicates()

        # 3. Drop null columns
        df, dropped_columns = self._drop_null_columns(df, config)

        # 4. Impute missing values
        df = self._impute_missing_values(df, config)

        # 5. Apply confirmed semantic column mappings
        df, renamed_columns = self._apply_column_mappings(df, config.column_mappings)

        # 6. Post-cleaning quality snapshot
        after_quality = self._compute_quality_snapshot(df)

        # 7. Export cleaned dataset
        output_file = self._export_dataframe(df, dataset_id, config.export_format)

        elapsed = round(time.perf_counter() - start_time, 3)

        return CleaningReport(
            dataset_id=dataset_id,
            source_file=os.path.abspath(file_path),
            output_file=output_file,
            export_format=config.export_format,
            rows_removed=before_quality.row_count - after_quality.row_count,
            dropped_columns=dropped_columns,
            renamed_columns=renamed_columns,
            before_quality=before_quality,
            after_quality=after_quality,
            quality_improvement=round(
                after_quality.overall_score - before_quality.overall_score, 2
            ),
            completeness_improvement=round(
                after_quality.completeness_score - before_quality.completeness_score, 2
            ),
            execution_time_seconds=elapsed,
        )