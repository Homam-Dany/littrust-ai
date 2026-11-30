from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from .accounts_api import router as accounts
from .admin_api import router as admin
from .catalog_api import imports
from .catalog_api import router as catalog
from .config import Settings
from .db import Database
from .dependencies import DB
from .http import LOGGER, HttpBoundary
from .lab_api import router as lab
from .lab_collection import router as collection
from .lab_team import router as team
from .models import Installation

PREFIX = "/api/v1"


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or Settings.from_env()
    database = Database(cfg.database_url)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        try:
            database.bind_mode(cfg.mode)
            yield
        finally:
            database.engine.dispose()

    app = FastAPI(
        title="LitTrust AI",
        version="0.1.0",
        docs_url=f"{PREFIX}/docs",
        openapi_url=f"{PREFIX}/openapi.json",
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.settings = cfg
    app.state.database = database
    app.add_middleware(HttpBoundary)
    for router in (accounts, catalog, imports, admin, lab, collection, team):
        app.include_router(router, prefix=PREFIX)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request, _exc) -> JSONResponse:
        return JSONResponse({"detail": "Paramètres ou données invalides."}, status_code=422)

    @app.exception_handler(SQLAlchemyError)
    async def storage_error(_request, exc: SQLAlchemyError) -> JSONResponse:
        LOGGER.error("Database operation failed (%s)", type(exc).__name__)
        return JSONResponse({"detail": "Stockage temporairement indisponible."}, status_code=503)

    @app.get(f"{PREFIX}/health/live", tags=["Supervision"])
    def live() -> dict:
        return {"status": "ok"}

    @app.get(f"{PREFIX}/health/ready", tags=["Supervision"])
    def ready(db: DB) -> dict:
        try:
            mode = db.scalar(select(Installation.mode).where(Installation.id == 1))
        except SQLAlchemyError as exc:
            raise HTTPException(503, "Base indisponible.") from exc
        if mode != cfg.mode:
            raise HTTPException(503, "Base indisponible.")
        return {"status": "ready"}

    return app
