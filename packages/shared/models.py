from typing import List, Optional
from pydantic import BaseModel, Field


class ColumnMetadata(BaseModel):
    """Represents the schema metadata for a single column."""
    name: str = Field(..., description="The name of the column.")
    data_type: str = Field(..., description="The inferred or explicit SQL data type.")
    nullable: bool = Field(default=True, description="Whether the column accepts null values.")
    description: Optional[str] = Field(default=None, description="Semantic description of the column.")


class ColumnProfile(ColumnMetadata):
    """Extends ColumnMetadata with PySpark statistical profiling metrics."""
    null_count: int = Field(default=0, description="Total number of null values.")
    null_percentage: float = Field(default=0.0, description="Percentage of null values (0-100).")
    distinct_count: int = Field(default=0, description="Approximate or exact number of unique values.")


class QualityReport(BaseModel):
    """Data quality summary computed from profiling metrics."""
    completeness_score: float = Field(..., description="Percentage of non-null cells (0-100).")
    uniqueness_score: float = Field(..., description="Percentage of non-duplicate rows (0-100).")
    overall_score: float = Field(..., description="Weighted composite quality score (0-100).")
    issues: List[str] = Field(default_factory=list, description="Detected data quality warnings.")


class DatasetSchema(BaseModel):
    """Represents the full schema contract for an ingested dataset."""
    dataset_id: str = Field(..., description="Unique identifier for the dataset.")
    name: str = Field(..., description="Human-readable name of the dataset.")
    columns: List[ColumnMetadata] = Field(default_factory=list)


class DatasetProfile(BaseModel):
    """Full dataset ingestion result including schema, profiling, and quality report."""
    dataset_id: str
    name: str
    file_path: str
    row_count: int
    column_count: int
    duplicate_rows: int
    columns: List[ColumnProfile]
    quality: QualityReport


class TargetColumnDefinition(BaseModel):
    """A canonical enterprise schema column to map incoming columns against."""
    name: str
    description: str = ""


class SchemaMappingRequest(BaseModel):
    """Request payload for semantic schema mapping."""
    target_schema_name: str = Field(default="enterprise_default")
    target_columns: List[TargetColumnDefinition]


class SchemaMappingMatch(BaseModel):
    """Single source-to-target semantic mapping result."""
    source_column: str
    target_column: str
    similarity_score: float = Field(..., description="Cosine similarity score between 0 and 1.")
    confidence: str = Field(..., description="HIGH (>=0.80), MEDIUM (>=0.60), or LOW (<0.60).")


class SchemaMappingResponse(BaseModel):
    """Full semantic mapping response for a dataset."""
    dataset_id: str
    target_schema_name: str
    mappings: List[SchemaMappingMatch]
