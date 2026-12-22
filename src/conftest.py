import datetime as dt
import typing as t
from unittest.mock import MagicMock

import pytest
import time_machine
from dependency_injector import providers as p
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session
from sqlalchemy_utils import create_database, database_exists

from src.api.current_user import get_current_user
from src.consts import WIRE_MODULES
from src.containers import (
    Container,
)
from src.containers import container as container_obj
from src.domain import models
from src.infrastructure.sqlalchemy.connection import custom_mapper_registry
from src.main import app
from src.tests.factories import BaseSQLAlchemyFactory, UserFactory
from src.tests.fake_service import IdlePasswordService


@pytest.fixture
def client() -> TestClient:
    return TestClient(app=app)


@pytest.fixture
def user() -> models.User:
    return UserFactory.create()


@pytest.fixture
def user_client(client: TestClient, user: models.User) -> t.Generator[TestClient]:
    app.dependency_overrides[get_current_user] = lambda: user
    yield client
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def freeze_time_by_default():
    FROZEN_TIME = dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=dt.UTC)
    with time_machine.travel(FROZEN_TIME, tick=False):
        yield


def _set_session_on_factory_child_classes(
    session: Session,
    factory: type[BaseSQLAlchemyFactory[models.BaseModel]],
) -> None:
    for child in factory.__subclasses__():
        child._meta.sqlalchemy_session = session
        _set_session_on_factory_child_classes(session, child)


@pytest.fixture(scope="session")
def db_engine() -> Engine:
    return container_obj.db_engine()


@pytest.fixture(scope="session")
def setup_database(db_engine: Engine) -> t.Generator[None]:
    if not database_exists(url=db_engine.url):
        create_database(url=db_engine.url)

    with db_engine.begin() as connection:
        connection.execute(text('CREATE EXTENSION IF NOT EXISTS "btree_gist";'))

    container_obj.map_tables()
    custom_mapper_registry.metadata.create_all(db_engine)
    yield
    custom_mapper_registry.metadata.drop_all(db_engine)


@pytest.fixture
def db(
    setup_database: None,
    db_engine: Engine,
) -> t.Generator[Session]:
    connection = db_engine.connect()
    transaction = connection.begin_nested()

    session = Session(connection)
    session.commit = MagicMock(side_effect=session.flush)
    container_obj.session.override(p.Object(session))
    _set_session_on_factory_child_classes(session, BaseSQLAlchemyFactory)

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(scope="session", autouse=True)
def wire_container() -> t.Generator[None]:
    container_obj.wire(modules=WIRE_MODULES)
    yield
    container_obj.unwire()


@pytest.fixture
def container() -> t.Generator[Container]:
    container_obj.password_service.override(IdlePasswordService())

    try:
        yield container_obj
    finally:
        container_obj.reset_override()
        container_obj.reset_singletons()
        container_obj.shutdown_resources()
