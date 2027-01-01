from fastapi import APIRouter, HTTPException

from apps.api.core.config import settings
from packages.cleaning.cleaner import DataCleaner
from packages.shared.cleaning_models import CleaningConfig, CleaningReport
from packages.storage.supabase_client import MetadataRepository

router = APIRouter(prefix="/datasets", tags=["Data Cleaning"])


def get_repository() -> MetadataRepository:
    return MetadataRepository(
        supabase_url=settings.supabase_url or "",
        supabase_key=settings.supabase_service_role_key or "",
    )


@router.post("/{dataset_id}/clean", response_model=CleaningReport)
def clean_dataset(dataset_id: str, config: CleaningConfig):
    """
    Apply automated PySpark cleaning, confirmed semantic column renames,
    export to CSV/Parquet, and return before-vs-after data quality metrics.
    """
    try:
        repo = get_repository()
        response = (
            repo.client.table("datasets")
            .select("dataset_id, file_path")
            .eq("dataset_id", dataset_id)
            .execute()
        )
        if not response.data:
            raise HTTPException(
                status_code=404, detail=f"Dataset '{dataset_id}' not found in Supabase."
            )

        file_path = response.data[0]["file_path"]
        cleaner = DataCleaner()
        return cleaner.clean_dataset(
            dataset_id=dataset_id,
            file_path=file_path,
            config=config,
        )
    except HTTPException:
        raise
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Data cleaning failed: {exc}")