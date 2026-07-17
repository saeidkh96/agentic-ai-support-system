from langchain_ollama import ChatOllama


from app.config import settings
from langchain_ollama import ChatOllama

model = ChatOllama(
    model=settings.ollama_model,
    base_url=settings.ollama_base_url,
    temperature=0,
)

response = model.invoke(
    "Reply with only one word: connected"
)

print(response.content)