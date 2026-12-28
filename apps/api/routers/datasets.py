import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from packages.profiling.analyzer import DatasetAnalyzer
from packages.shared.models import DatasetSchema

router = APIRouter(prefix="/datasets", tags=["Datasets"])

# Ensure our local staging area exists
UPLOAD_DIR = os.path.abspath("data/raw")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", response_model=DatasetSchema)
async def upload_dataset(file: UploadFile = File(...)) -> DatasetSchema:
    """
    Accepts a raw dataset file, stages it, and triggers the PySpark profiling engine.
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=400, 
            detail="Only CSV files are supported in this release."
        )
        
    # Create an absolute path for Spark to resolve correctly on Windows/Linux
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    try:
        # Stream the file to disk to prevent RAM exhaustion on large files
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Trigger real PySpark analysis
        analyzer = DatasetAnalyzer()
        schema = analyzer.analyze_csv(file_path, file.filename)
        
        return schema
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Data processing failed: {str(e)}"
        )
