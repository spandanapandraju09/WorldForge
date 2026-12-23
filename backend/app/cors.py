"""Allow explicit frontend development origins; CORS is not authentication."""
import os

from fastapi.middleware.cors import CORSMiddleware


def configure_cors(app, env=None):
    env = os.environ if env is None else env
    origins = [origin.strip() for origin in env.get(
        "WORLDFORGE_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",") if origin.strip()]
    if "*" in origins:
        raise ValueError("Use explicit origins for WORLDFORGE_CORS_ORIGINS")
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
