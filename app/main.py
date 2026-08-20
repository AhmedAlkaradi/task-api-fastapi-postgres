from fastapi import FastAPI

from app.routers import auth, tasks

app = FastAPI(
    title="Task API",
    description="JWT-authenticated task management. Register, log in, manage tasks.",
    version="0.1.0",
)

app.include_router(auth.router)
app.include_router(tasks.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    """Return a simple liveness check."""
    return {"status": "ok"}
