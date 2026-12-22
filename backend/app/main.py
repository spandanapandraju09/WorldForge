from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.agent import router as agent_router
from app.streaming import router, close_peer


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_peer()


app = FastAPI(
    title="WorldForge API",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(router)
app.include_router(agent_router)


@app.get("/")
def root():
    return {"message": "WorldForge backend is running"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "worldforge-backend"
    }
