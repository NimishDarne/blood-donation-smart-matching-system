"""FastAPI application entry point."""

from __future__ import annotations

import logging
import sqlite3
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.database.init_db import initialize_database
from app.utils.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Ensure the schema exists before the API accepts traffic."""
    initialize_database()
    logger.info("Database initialized")
    yield


app = FastAPI(
    title="AI-Powered Blood Donation Smart Matching System",
    description="Rank compatible, eligible, nearby donors and predict response likelihood.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)


@app.exception_handler(sqlite3.DatabaseError)
async def database_error_handler(_: Request, error: sqlite3.DatabaseError) -> JSONResponse:
    logger.exception("Database operation failed: %s", error)
    return JSONResponse(
        status_code=500,
        content={"detail": "A database error occurred. Check the server logs."},
    )
