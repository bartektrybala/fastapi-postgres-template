import logging
import typing as t

import pytest
from dependency_injector.wiring import Closing, Provide, inject
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.containers import Container
from src.main import app


@app.get("/dummy/closed_session")
@inject
async def dummy_closed_session(
    session: t.Annotated[Session, Depends(Closing[Provide[Container.session]])],
) -> dict[str, int]:
    session.execute(text("SELECT 1"))
    return {"ok": 1}


@app.get("/dummy/open_session")
@inject
async def dummy_open_session(
    session: t.Annotated[Session, Depends(Provide[Container.session])],
) -> dict[str, int]:
    session.execute(text("SELECT 1"))
    return {"ok": 1}


@pytest.fixture(autouse=True)
def wire_dummy_views(container: Container) -> None:
    # db fixture leaves its session override behind, we need the real resource
    container.reset_override()
    container.wire(modules=[__name__])


@pytest.mark.usefixtures("setup_database")
class TestOpenDbSessionMiddleware:
    def test_no_warning_when_session_closed(
        self,
        client: TestClient,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        # when
        with caplog.at_level(logging.WARNING, logger="src.api.middleware"):
            response = client.get(url="/dummy/closed_session")

        # then
        assert response.status_code == 200
        assert "DB session left open" not in caplog.text

    def test_warning_when_session_left_open(
        self,
        client: TestClient,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        # when
        with caplog.at_level(logging.WARNING, logger="src.api.middleware"):
            response = client.get(url="/dummy/open_session")

        # then
        assert response.status_code == 200
        assert "DB session left open after request" in caplog.text
