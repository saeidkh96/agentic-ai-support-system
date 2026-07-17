from app.graph.state import SupportState
from app.config import settings
from app.rag.vector_store import (
    embed_query,
    get_collection,
)




def retrieval_agent(state: SupportState) -> dict:
    ticket_text = state.get(
        "ticket_text",
        "",
    ).strip()

    if not ticket_text:
        return {
            "retrieved_documents": [],
            "retrieval_success": False,
            "retrieval_score": 0.0,
            "current_step": "retrieved",
            "logs": state.get("logs", [])
            + [
                "Retrieval failed: no ticket text was provided"
            ],
        }

    collection = get_collection()
    collection_size = collection.count()

    if collection_size == 0:
        return {
            "retrieved_documents": [],
            "retrieval_success": False,
            "retrieval_score": 0.0,
            "current_step": "retrieved",
            "logs": state.get("logs", [])
            + [
                "Retrieval failed: vector collection is empty"
            ],
        }

    query_embedding = embed_query(
        ticket_text,
    )

    result = collection.query(
        query_embeddings=[
            query_embedding,
        ],
        n_results=min(
            settings.retrieval_top_k,
            collection_size,
    ),
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    documents = result.get(
        "documents",
        [[]],
    )[0]

    metadatas = result.get(
        "metadatas",
        [[]],
    )[0]

    distances = result.get(
        "distances",
        [[]],
    )[0]

    retrieved_documents = []

    for content, metadata, distance in zip(
        documents,
        metadatas,
        distances,
    ):
        distance_value = float(distance)

        if (
            distance_value
            > settings.retrieval_max_distance
        ):
            continue

        similarity_score = 1 - distance_value

        retrieved_documents.append(
            {
                "source": metadata.get(
                    "source",
                    "unknown",
                ),
                "content": content,
                "chunk_index": metadata.get(
                    "chunk_index",
                    0,
                ),
                "distance": round(
                    distance_value,
                    4,
                ),
                "similarity_score": round(
                    similarity_score,
                    4,
                ),
            }
        )

    best_similarity = 0.0

    if retrieved_documents:
        best_similarity = max(
            document["similarity_score"]
            for document in retrieved_documents
        )

    retrieval_success = len(
        retrieved_documents
    ) > 0

    return {
        "retrieved_documents": retrieved_documents,
        "retrieval_success": retrieval_success,
        "retrieval_score": best_similarity,
        "current_step": "retrieved",
        "logs": state.get("logs", [])
        + [
            (
                "Semantic retrieval completed: "
                f"{len(retrieved_documents)} chunks retrieved "
                f"(best similarity={best_similarity:.3f})"
            )
        ],
    }