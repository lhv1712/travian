"""FastAPI application entrypoint for the local Travian-like simulation."""

from fastapi import FastAPI

app = FastAPI(title="Travian Local", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}