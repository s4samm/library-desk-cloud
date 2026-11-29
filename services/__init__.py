"""Independent HTTP services for loans and desk actions."""

from contextlib import asynccontextmanager

from shared import db


@asynccontextmanager
async def lifespan(_app):
    db.initialize()
    yield
