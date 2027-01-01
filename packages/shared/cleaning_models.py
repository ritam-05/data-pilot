from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class CleaningConfig(BaseModel):
    """Configuration options for the automated PySpark cleaning pipeline."""
    drop_duplicates: bool = Field(default=True, description="Remove exact duplicate rows")
    drop_all_null_columns: bool = Field(
        default=True, description="Drop columns where 100% of values are null"
    )
    high_null_threshold: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=100.0,
        description="Optional: drop columns with null percentage >= this threshold (e.g., 95.0)",
    )
    impute_numeric: Literal["none", "zero", "mean", "median"] = Field(
        default="median", description="Strategy for filling missing numeric values"
    )
    impute_string: Literal["none", "unknown", "empty"] = Field(
        default="unknown", description="Strategy for filling missing string values"
    )
    column_mappings: Dict[str, str] = Field(
        default_factory=dict,
        description="Confirmed {source_column: target_column} renames from semantic mapping",
    )
    export_format: Literal["csv", "parquet"] = Field(
        default="parquet", description="Output file format for the cleaned dataset"
    )


class QualitySnapshot(BaseModel):
    """Comparable data quality snapshot before or after cleaning."""
    row_count: int
    column_count: int
    duplicate_rows: int
    completeness_score: float
    uniqueness_score: float
    overall_score: float


class CleaningReport(BaseModel):
    """Full audit trail of transformations and quality gains."""
    dataset_id: str
    source_file: str
    output_file: str
    export_format: str
    rows_removed: int
    dropped_columns: List[str]
    renamed_columns: Dict[str, str]
    before_quality: QualitySnapshot
    after_quality: QualitySnapshot
    quality_improvement: float = Field(
        description="Net gain in overall_score (after - before)"
    )
    completeness_improvement: float = Field(
        description="Net gain in completeness_score (after - before)"
    )
    execution_time_seconds: float