from dependency_injector import containers as c
from dependency_injector import providers as p

from src.domain.auth.jwt_service import JWTTokenService
from src.domain.auth.request_user_service import RequestUserService
from src.domain.password_service import PasswordService
from src.domain.repository import UserRepository
from src.infrastructure.db_session import get_db_session, init_db_engine
from src.infrastructure.sqlalchemy.tables import map_tables
from src.sentry import init_sentry
from src.settings import Settings


class Container(c.DeclarativeContainer):
    settings = p.ThreadSafeSingleton(Settings)
    db_engine = p.ThreadSafeSingleton(init_db_engine, settings=settings)
    map_tables = p.Factory(map_tables)
    session = p.ContextLocalResource(get_db_session, db_engine=db_engine)
    init_sentry = p.Callable(init_sentry, settings=settings)

    password_service = p.Singleton(PasswordService)
    jwt_service = p.Singleton(JWTTokenService, settings=settings)
    user_repository = p.Factory(
        UserRepository, session=session, password_service=password_service
    )

    request_user_service = p.Singleton(
        RequestUserService,
        jwt_token_service=jwt_service,
        user_repository=user_repository,
    )


container = Container()
