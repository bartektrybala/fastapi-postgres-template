import logging

from dependency_injector.wiring import Provide, inject
from starlette.types import ASGIApp, Receive, Scope, Send

from src.containers import Container

logger = logging.getLogger(__name__)


class OpenDbSessionMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    @inject
    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
        container: Container = Provide[Container],
    ) -> None:
        try:
            await self.app(scope, receive, send)
        finally:
            if container.session.initialized:
                logger.warning(
                    "DB session left open after request %s %s. "
                    "Add Closing[Provide[Container.session]] to the route.",
                    scope["method"],
                    scope["path"],
                )
