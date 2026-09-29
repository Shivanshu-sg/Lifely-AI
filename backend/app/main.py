from fastapi import FastAPI

from app.models import Base
from app.core.database import engine, Base
from app.models import *

from app.api.auth import router as auth_router
from app.api.profile import router as profile_router

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Lifely AI API",
    version="0.1.0",
)

app.include_router(auth_router)
app.include_router(profile_router)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "lifely-api",
    }