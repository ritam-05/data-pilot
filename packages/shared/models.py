from pydantic import BaseModel, Field
from typing import List, Optional

class ColumnMetadata(BaseModel):
    """
    Represents the schema and profiling metadata for a single column.
    """
    name: str = Field(..., description="The name of the column.")
    data_type: str = Field(..., description="The inferred or explicit SQL data type.")
    nullable: bool = Field(default=True, description="Whether the column accepts null values.")
    description: Optional[str] = Field(default=None, description="AI-generated semantic description of the column.")

class DatasetSchema(BaseModel):
    """
    Represents the full schema contract for an ingested dataset.
    """
    dataset_id: str = Field(..., description="Unique identifier for the dataset.")
    name: str = Field(..., description="Human-readable name of the dataset.")
    columns: List[ColumnMetadata] = Field(default_factory=list, description="List of columns belonging to the dataset.")