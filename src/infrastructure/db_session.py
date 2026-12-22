import typing as t

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from src.settings import Settings


def init_db_engine(settings: Settings) -> Engine:
    return create_engine(url=settings.database_url)


def get_db_session(db_engine: Engine) -> t.Generator[Session]:
    session = Session(bind=db_engine)
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
