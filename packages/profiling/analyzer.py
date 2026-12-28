import uuid
from packages.shared.spark_manager import SparkManager
from packages.shared.models import DatasetSchema, ColumnMetadata

class DatasetAnalyzer:
    """
    Analyzes raw datasets using PySpark to infer schemas and compute metadata.
    """
    def __init__(self):
        # Retrieve the singleton Spark session
        self.spark = SparkManager().get_session()
        
    def analyze_csv(self, file_path: str, dataset_name: str) -> DatasetSchema:
        """
        Reads a CSV file via Spark, infers its schema, and maps it to Pydantic models.
        """
        # Spark natively reads the file and infers types across the cluster/local cores
        df = self.spark.read.csv(
            file_path, 
            header=True, 
            inferSchema=True
        )
        
        columns = []
        for field in df.schema.fields:
            columns.append(
                ColumnMetadata(
                    name=field.name,
                    # Convert Spark DataType objects to readable strings
                    data_type=field.dataType.typeName(),
                    nullable=field.nullable
                )
            )
            
        return DatasetSchema(
            dataset_id=str(uuid.uuid4()),
            name=dataset_name,
            columns=columns
        )
