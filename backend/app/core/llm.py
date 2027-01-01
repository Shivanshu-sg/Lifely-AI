from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama


from app.core.config import settings


def get_groq_llm(
    model: str | None = None,
    temperature: float = 0.0,
) -> ChatGroq:
    """Return a configured ChatGroq client for testing and agent nodes."""
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set in backend/.env")

    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=model or settings.GROQ_MODEL,
        temperature=temperature,
    )


def get_ollama_llm(
    model: str | None = None,
    base_url: str | None = None,
    temperature: float = 0.0,
):
    """Return a configured ChatOllama client for local testing and agent nodes."""

    return ChatOllama(
        model=model or settings.OLLAMA_MODEL,
        base_url=base_url or settings.OLLAMA_BASE_URL,
        temperature=temperature,
        keep_alive="15m"
    )
