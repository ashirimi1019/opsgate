from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.app.db import run_migrations
from api.app.routers import approvals, assistant, companies, contacts, dashboard, tasks, transactions


@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.environ.get("OPSGATE_RUN_MIGRATIONS", "").lower() == "true":
        run_migrations()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="OpsGate API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["content-type"],
    )
    app.include_router(companies.router)
    app.include_router(contacts.router)
    app.include_router(transactions.router)
    app.include_router(tasks.router)
    app.include_router(dashboard.router)
    app.include_router(assistant.router)
    app.include_router(approvals.router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
