import os
import logging
from pyspark.sql import SparkSession

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SparkManager:
    """
    Singleton class to manage the Apache Spark Session.
    Ensures only one active JVM/SparkContext exists during the application lifecycle.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SparkManager, cls).__new__(cls)
            cls._instance._initialize_spark()
        return cls._instance

    def _initialize_spark(self):
        logger.info("Initializing PySpark Session for DataPilot...")
        
        # Mitigate local development networking issues (especially on Windows)
        os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"
        
        self.spark = (
            SparkSession.builder
            .appName("DataPilot-Engine")
            # local[*] utilizes all available logical cores on the host machine
            .master("local[*]") 
            # Cap memory usage so it doesn't starve the local machine
            .config("spark.driver.memory", "4g")
            # Reduce default partitions from 200 to 4 for local performance
            .config("spark.sql.shuffle.partitions", "4")
            # Disable Spark UI locally to prevent port collisions with FastAPI
            .config("spark.ui.enabled", "false")
            # Suppress excessive logging from Hadoop/Parquet
            .config("spark.driver.extraJavaOptions", "-Dlog4j.logger.org.apache.hadoop=ERROR")
            .getOrCreate()
        )
        
        # Set Spark logger to WARN to keep our terminal clean
        self.spark.sparkContext.setLogLevel("WARN")
        logger.info("PySpark Session successfully initialized.")

    def get_session(self) -> SparkSession:
        """
        Retrieves the active SparkSession.
        """
        return self.spark