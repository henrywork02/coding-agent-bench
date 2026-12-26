from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

from .orders import initialize, list_orders


@asynccontextmanager
async def lifespan(_app):
    initialize()
    yield


app = FastAPI(title="Order Desk", lifespan=lifespan)


@app.get("/healthz")
def health():
    return {"status": "ok"}


@app.get("/api/orders")
def orders(
    status: Literal["shipped", "pending", "cancelled"] | None = None,
    start: date | None = None,
    end: date | None = None,
    page: int = Query(1, ge=1, le=1_000_000),
    page_size: int = Query(3, ge=1, le=100),
):
    if start and end and start > end:
        raise HTTPException(422, "Start date must not be after end date")
    return list_orders(status, start, end, page, page_size)


dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if (dist / "index.html").is_file():
    app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
