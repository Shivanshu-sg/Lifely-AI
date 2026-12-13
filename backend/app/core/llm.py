from langchain_groq import ChatGroq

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
