import os
import shutil
from typing import List, Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException
from apps.api.core.config import settings
from packages.profiling.profiler import DatasetProfiler
from packages.storage.supabase_client import MetadataRepository
from packages.schema_mapper.mapper import SemanticSchemaMapper
from packages.shared.models import (
    DatasetProfile,
    SchemaMappingRequest,
    SchemaMappingResponse,
)

router = APIRouter(prefix="/datasets", tags=["Datasets"])

UPLOAD_DIR = os.path.abspath("data/raw")
os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_repository() -> MetadataRepository:
    return MetadataRepository(
        supabase_url=settings.supabase_url or "",
        supabase_key=settings.supabase_service_role_key or "",
    )


@router.post("/upload", response_model=DatasetProfile)
async def upload_dataset(file: UploadFile = File(...)) -> DatasetProfile:
    """
    Uploads a CSV, profiles it with PySpark, scores data quality,
    and persists metadata to Supabase.
    """
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported in this release.",
        )

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        profiler = DatasetProfiler()
        profile = profiler.profile_csv(file_path, file.filename)

        repo = get_repository()
        repo.save_dataset_profile(profile)

        return profile
    except ValueError as ve:
        raise HTTPException(status_code=500, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Data processing failed: {str(e)}",
        )


@router.get("/", response_model=List[Dict[str, Any]])
async def list_datasets() -> List[Dict[str, Any]]:
    """Lists all ingested datasets from Supabase."""
    try:
        repo = get_repository()
        return repo.list_datasets()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{dataset_id}/map-schema", response_model=SchemaMappingResponse)
async def map_dataset_schema(
    dataset_id: str,
    payload: SchemaMappingRequest,
) -> SchemaMappingResponse:
    """
    Semantically maps a dataset's columns (fetched from Supabase)
    to a target enterprise schema using local BGE embeddings and ChromaDB.
    """
    try:
        repo = get_repository()
        columns = repo.get_dataset_columns(dataset_id)
        if not columns:
            raise HTTPException(status_code=404, detail="Dataset not found.")

        source_col_names = [col["name"] for col in columns]

        mapper = SemanticSchemaMapper(
            chroma_host=settings.chroma_db_host,
            chroma_port=settings.chroma_db_port,
            model_name=settings.embedding_model_name,
        )
        mappings = mapper.map_columns(
            source_columns=source_col_names,
            target_schema_name=payload.target_schema_name,
            target_columns=payload.target_columns,
        )

        return SchemaMappingResponse(
            dataset_id=dataset_id,
            target_schema_name=payload.target_schema_name,
            mappings=mappings,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Schema mapping failed: {str(e)}")
