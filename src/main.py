import logging

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware import OpenDbSessionMiddleware
from src.api.routers.health import router as health_router
from src.api.routers.login import router as login_router
from src.api.routers.me import router as me_router
from src.api.routers.register import router as register_router
from src.containers import container
from src.lifespan import lifespan
from src.logs import EndpointFilter

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=container.settings().allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(OpenDbSessionMiddleware)


api_router = APIRouter(prefix="/api")

api_router.include_router(router=health_router)
api_router.include_router(router=login_router)
api_router.include_router(router=me_router)
api_router.include_router(router=register_router)

app.include_router(router=api_router)


logging.basicConfig(level=logging.INFO, format="%(levelname)s:\t  %(message)s")
logging.getLogger("uvicorn.access").addFilter(
    EndpointFilter(excluded_endpoints=container.settings().excluded_logging_endpoints)
)
