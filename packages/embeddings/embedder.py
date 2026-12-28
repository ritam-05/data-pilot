import logging
from typing import List
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class LocalEmbedder:
    """
    Singleton wrapper around sentence-transformers so the local embedding model
    is loaded into memory only once per process.
    """
    _instance = None
    _model = None

    def __new__(cls, model_name: str = "BAAI/bge-small-en-v1.5"):
        if cls._instance is None:
            cls._instance = super(LocalEmbedder, cls).__new__(cls)
            logger.info(f"Loading local embedding model: {model_name}...")
            cls._model = SentenceTransformer(model_name)
            logger.info("Embedding model loaded successfully.")
        return cls._instance

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generates normalized dense vector embeddings for a list of strings."""
        embeddings = self._model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()
