from fastapi import FastAPI

from app.models import Base
from app.core.database import engine


app = FastAPI(
    title="Lifely AI API",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "lifely-api",
    }