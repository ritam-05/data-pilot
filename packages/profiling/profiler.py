import uuid
import logging
from typing import List
from pyspark.sql import functions as F
from packages.shared.spark_manager import SparkManager
from packages.shared.models import ColumnProfile, DatasetProfile
from packages.quality.scorer import DataQualityScorer

logger = logging.getLogger(__name__)


class DatasetProfiler:
    """
    Performs distributed statistical profiling on raw datasets using PySpark.
    """

    def __init__(self):
        self.spark = SparkManager().get_session()
        self.scorer = DataQualityScorer()

    def profile_csv(self, file_path: str, dataset_name: str) -> DatasetProfile:
        logger.info(f"Starting PySpark profiling for {dataset_name}...")
        df = self.spark.read.csv(file_path, header=True, inferSchema=True)

        row_count = df.count()
        column_count = len(df.columns)
        distinct_row_count = df.dropDuplicates().count() if row_count > 0 else 0
        duplicate_rows = row_count - distinct_row_count

        # Build a single-pass aggregation expression for all columns
        agg_exprs = []
        for idx, col_name in enumerate(df.columns):
            safe_col = F.col(f"`{col_name}`")
            agg_exprs.append(
                F.sum(F.when(safe_col.isNull(), 1).otherwise(0)).alias(f"null_{idx}")
            )
            agg_exprs.append(
                F.countDistinct(safe_col).alias(f"distinct_{idx}")
            )

        stats_row = df.agg(*agg_exprs).collect()[0] if column_count > 0 else None

        column_profiles: List[ColumnProfile] = []
        for idx, field in enumerate(df.schema.fields):
            null_cnt = int(stats_row[f"null_{idx}"] or 0) if stats_row else 0
            distinct_cnt = int(stats_row[f"distinct_{idx}"] or 0) if stats_row else 0
            null_pct = round((null_cnt / row_count) * 100.0, 2) if row_count > 0 else 0.0

            column_profiles.append(
                ColumnProfile(
                    name=field.name,
                    data_type=field.dataType.typeName(),
                    nullable=field.nullable,
                    null_count=null_cnt,
                    null_percentage=null_pct,
                    distinct_count=distinct_cnt,
                )
            )

        quality_report = self.scorer.evaluate(
            row_count=row_count,
            duplicate_rows=duplicate_rows,
            columns=column_profiles,
        )

        return DatasetProfile(
            dataset_id=str(uuid.uuid4()),
            name=dataset_name,
            file_path=file_path,
            row_count=row_count,
            column_count=column_count,
            duplicate_rows=duplicate_rows,
            columns=column_profiles,
            quality=quality_report,
        )
