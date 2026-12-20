"""Rebuilds must keep the previous index available until replacement data is ready."""

from unittest.mock import Mock

import chromadb
import pytest

from app.rag import ingest


@pytest.fixture
def index(tmp_path, monkeypatch):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text("New instructions", encoding="utf-8")
    collection = chromadb.PersistentClient(path=str(tmp_path / "db")).create_collection(
        "support_test", embedding_function=None,
    )
    collection.add(
        ids=["guide.md-chunk-0", "removed.md-chunk-0", "guide.md-chunk-1"],
        embeddings=[[1.0, 0.0]] * 3,
        documents=["Old instructions", "Removed file", "Old tail"],
    )
    monkeypatch.setattr(ingest, "KNOWLEDGE_BASE_PATH", docs)
    monkeypatch.setattr(ingest, "get_collection", lambda: collection)
    monkeypatch.setattr(ingest, "embed_documents", lambda texts: [[0.0, 1.0]] * len(texts))
    return collection


def test_rebuild_updates_existing_chunks_and_prunes_only_stale_ids(index):
    for _ in range(2):
        ingest.ingest_knowledge_base()
        result = index.get(include=["documents", "metadatas"])
        assert result["ids"] == ["guide.md-chunk-0"]
        assert result["documents"] == ["New instructions"]
        assert result["metadatas"] == [{"source": "guide.md", "chunk_index": 0}]


@pytest.mark.parametrize("failure", ["embed", "write"])
def test_failed_rebuild_does_not_preemptively_erase_the_index(index, monkeypatch, failure):
    before = index.get(include=["documents"])
    error = Mock(side_effect=RuntimeError("Refresh failed"))
    if failure == "embed":
        monkeypatch.setattr(ingest, "embed_documents", error)
    else:
        monkeypatch.setattr(index, "upsert", error)
        monkeypatch.setattr(index, "add", error)

    with pytest.raises(RuntimeError, match="Refresh failed"):
        ingest.ingest_knowledge_base()

    after = index.get(include=["documents"])
    assert after["ids"] == before["ids"]
    assert after["documents"] == before["documents"]


def test_empty_source_keeps_last_index(index):
    (ingest.KNOWLEDGE_BASE_PATH / "guide.md").unlink()
    ingest.ingest_knowledge_base()
    assert index.count() == 3
