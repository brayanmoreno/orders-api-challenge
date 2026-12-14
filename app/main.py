from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import orders
from app.seed import init_db

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


class FrontendFiles(StaticFiles):
    """Static files the browser always revalidates, so edits show up on the next load."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache"
        return response


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Orders API", version="1.4.1", lifespan=lifespan)
app.include_router(orders.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# Va al final: "/" atrapa cualquier ruta que no haya tomado la API.
app.mount("/", FrontendFiles(directory=FRONTEND_DIR, html=True), name="frontend")
