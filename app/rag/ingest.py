from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.vector_store import (
    embed_documents,
    get_collection,
)


KNOWLEDGE_BASE_PATH = Path("data/knowledge_base")

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def load_markdown_documents() -> list[dict]:
    if not KNOWLEDGE_BASE_PATH.exists():
        raise FileNotFoundError(
            "Knowledge-base directory was not found: "
            f"{KNOWLEDGE_BASE_PATH.resolve()}"
        )

    documents = []

    for file_path in sorted(
        KNOWLEDGE_BASE_PATH.glob("*.md")
    ):
        content = file_path.read_text(
            encoding="utf-8",
        )

        documents.append(
            {
                "source": file_path.name,
                "content": content,
            }
        )

    return documents


def split_documents(
    documents: list[dict],
) -> list[dict]:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
    )

    chunks = []

    for document in documents:
        split_texts = text_splitter.split_text(
            document["content"],
        )

        for chunk_index, chunk_text in enumerate(
            split_texts
        ):
            chunks.append(
                {
                    "id": (
                        f"{document['source']}"
                        f"-chunk-{chunk_index}"
                    ),
                    "source": document["source"],
                    "chunk_index": chunk_index,
                    "content": chunk_text,
                }
            )

    return chunks


def ingest_knowledge_base() -> None:
    documents = load_markdown_documents()
    chunks = split_documents(documents)

    if not chunks:
        print("No knowledge-base documents found.")
        return

    collection = get_collection()

    # Rebuild the collection content to avoid stale chunks.
    existing_data = collection.get()

    existing_ids = existing_data.get(
        "ids",
        [],
    )

    if existing_ids:
        collection.delete(
            ids=existing_ids,
        )

    chunk_texts = [
        chunk["content"]
        for chunk in chunks
    ]

    embeddings = embed_documents(
        chunk_texts,
    )

    collection.add(
        ids=[
            chunk["id"]
            for chunk in chunks
        ],
        documents=chunk_texts,
        metadatas=[
            {
                "source": chunk["source"],
                "chunk_index": chunk["chunk_index"],
            }
            for chunk in chunks
        ],
        embeddings=embeddings,
    )

    print(
        f"Ingested {len(chunks)} chunks "
        f"from {len(documents)} documents."
    )

    print(
        f"Collection now contains "
        f"{collection.count()} chunks."
    )


if __name__ == "__main__":
    ingest_knowledge_base()