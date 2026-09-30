from packages.shared.spark_manager import SparkManager
from packages.shared.models import ColumnMetadata

def run_tests():
    print("--- Test 1: Pydantic Validation ---")
    col = ColumnMetadata(name="user_age", data_type="integer")
    print(col.model_dump())

    print("\n--- Test 2: Spark Singleton ---")
    spark1 = SparkManager().get_session()
    spark2 = SparkManager().get_session()
    print(f"Spark sessions match: {spark1 is spark2}")

if __name__ == "__main__":
    run_tests()