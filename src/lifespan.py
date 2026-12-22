from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.consts import WIRE_MODULES
from src.containers import container


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    container.map_tables()
    container.init_sentry()
    container.wire(modules=WIRE_MODULES)

    yield
    container.reset_singletons()
    container.shutdown_resources()
