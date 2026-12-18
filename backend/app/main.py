from fastapi import FastAPI

app = FastAPI(
    title = "WorldForge API",
    description="Backend API for the WorldForge stimulator",
    version="0.1.1"
)

@app.get("/")
def root():
    return {"message":"WorldForge backend is running"}

@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "service": "worldforge-backend"
    }