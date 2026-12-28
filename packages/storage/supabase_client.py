import logging
from typing import List, Dict, Any
from supabase import create_client, Client
from packages.shared.models import DatasetProfile

logger = logging.getLogger(__name__)


class MetadataRepository:
    """
    Repository Pattern implementation for persisting and querying
    dataset metadata in Supabase PostgreSQL.
    """

    def __init__(self, supabase_url: str, supabase_key: str):
        if not supabase_url or not supabase_key:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in .env."
            )
        self.client: Client = create_client(supabase_url, supabase_key)

        # New Supabase opaque keys (sb_secret_ / sb_publishable_) are not JWTs.
        # Remove the Bearer header so PostgREST authenticates via the apikey header.
        if supabase_key.startswith(("sb_secret_", "sb_publishable_")):
            self.client.postgrest.session.headers.pop("Authorization", None)
            self.client.postgrest.session.headers.pop("authorization", None)

    def save_dataset_profile(self, profile: DatasetProfile) -> None:
        """Persists a dataset summary and its column profiles atomically."""
        dataset_record = {
            "dataset_id": profile.dataset_id,
            "name": profile.name,
            "file_path": profile.file_path,
            "row_count": profile.row_count,
            "column_count": profile.column_count,
            "duplicate_rows": profile.duplicate_rows,
            "quality_score": profile.quality.overall_score,
        }

        self.client.table("datasets").insert(dataset_record).execute()

        column_records = [
            {
                "dataset_id": profile.dataset_id,
                "name": col.name,
                "data_type": col.data_type,
                "nullable": col.nullable,
                "null_count": col.null_count,
                "null_percentage": col.null_percentage,
                "distinct_count": col.distinct_count,
                "description": col.description,
            }
            for col in profile.columns
        ]

        if column_records:
            self.client.table("dataset_columns").insert(column_records).execute()

        logger.info(f"Persisted dataset {profile.dataset_id} ({profile.name}) to Supabase.")

    def list_datasets(self) -> List[Dict[str, Any]]:
        """Returns all ingested datasets ordered by newest first."""
        response = (
            self.client.table("datasets")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        return response.data

    def get_dataset_columns(self, dataset_id: str) -> List[Dict[str, Any]]:
        """Fetches all column metadata for a specific dataset."""
        response = (
            self.client.table("dataset_columns")
            .select("*")
            .eq("dataset_id", dataset_id)
            .execute()
        )
        return response.data
