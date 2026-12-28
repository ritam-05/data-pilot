import logging
from typing import List
import chromadb
from packages.embeddings.embedder import LocalEmbedder
from packages.shared.models import TargetColumnDefinition, SchemaMappingMatch

logger = logging.getLogger(__name__)


class SemanticSchemaMapper:
    """
    Uses local BGE embeddings and ChromaDB cosine similarity search to map
    source dataset columns to a target enterprise schema.
    """

    def __init__(
        self,
        chroma_host: str = "localhost",
        chroma_port: int = 8001,
        model_name: str = "BAAI/bge-small-en-v1.5",
    ):
        self.client = chromadb.HttpClient(host=chroma_host, port=chroma_port)
        self.embedder = LocalEmbedder(model_name=model_name)

    def map_columns(
        self,
        source_columns: List[str],
        target_schema_name: str,
        target_columns: List[TargetColumnDefinition],
    ) -> List[SchemaMappingMatch]:
        collection_name = f"schema_{target_schema_name}".lower().replace(" ", "_")

        # Recreate collection for clean deterministic target schema indexing
        try:
            self.client.delete_collection(name=collection_name)
        except Exception:
            pass

        collection = self.client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        target_texts = [
            f"{col.name}: {col.description}".strip(": ") for col in target_columns
        ]
        target_embeddings = self.embedder.embed_texts(target_texts)

        collection.add(
            ids=[col.name for col in target_columns],
            documents=target_texts,
            embeddings=target_embeddings,
        )

        source_embeddings = self.embedder.embed_texts(source_columns)
        results = collection.query(
            query_embeddings=source_embeddings,
            n_results=1,
        )

        mappings: List[SchemaMappingMatch] = []
        for idx, src_col in enumerate(source_columns):
            matched_target = results["ids"][idx][0]
            # ChromaDB returns cosine distance (0 = identical, 2 = opposite)
            distance = results["distances"][idx][0]
            similarity = round(max(0.0, 1.0 - distance), 4)

            if similarity >= 0.80:
                confidence = "HIGH"
            elif similarity >= 0.60:
                confidence = "MEDIUM"
            else:
                confidence = "LOW"

            mappings.append(
                SchemaMappingMatch(
                    source_column=src_col,
                    target_column=matched_target,
                    similarity_score=similarity,
                    confidence=confidence,
                )
            )

        return mappings
