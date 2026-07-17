from pathlib import Path
from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import settings


CHROMA_PATH = Path(settings.chroma_path)

COLLECTION_NAME = "support_knowledge"

EMBEDDING_MODEL_NAME = settings.embedding_model


_embedding_model: SentenceTransformer | None = None
_chroma_client: Any | None = None


def get_embedding_model() -> SentenceTransformer:
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = SentenceTransformer(
            EMBEDDING_MODEL_NAME,
        )

    return _embedding_model


def get_chroma_client() -> Any:
    global _chroma_client

    if _chroma_client is None:
        CHROMA_PATH.mkdir(
            parents=True,
            exist_ok=True,
        )

        _chroma_client = chromadb.PersistentClient(
            path=str(CHROMA_PATH),
        )

    return _chroma_client


def get_collection() -> Any:
    client = get_chroma_client()

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "description": (
                "Support system knowledge-base documents"
            ),
            "hnsw:space": "cosine",
        },
    )


def embed_documents(
    texts: list[str],
) -> list[list[float]]:
    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.encode_document(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return embeddings.tolist()


def embed_query(
    query: str,
) -> list[float]:
    if not query.strip():
        raise ValueError(
            "The query cannot be empty."
        )

    model = get_embedding_model()

    embedding = model.encode_query(
        query,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return embedding.tolist()