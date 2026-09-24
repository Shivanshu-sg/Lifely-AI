from fastapi import FastAPI

from app.models import Base
from app.core.database import engine

from app.api.auth import router as auth_router

app = FastAPI(
    title="Lifely AI API",
    version="0.1.0",
)

app.include_router(auth_router)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "lifely-api",
    }