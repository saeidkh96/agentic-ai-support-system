from app.rag.retriever import retrieval_agent


state = {
    "ticket_text": (
        "The application crashes every time "
        "I try to export a file"
    ),
    "logs": [],
}


result = retrieval_agent(state)

print(result)