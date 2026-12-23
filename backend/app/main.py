from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.agent import router as agent_router
from app.streaming import router, close_peer
from app.simulation import simulation


@asynccontextmanager
async def lifespan(app: FastAPI):
    simulation.configure()
    try:
        yield
    finally:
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
