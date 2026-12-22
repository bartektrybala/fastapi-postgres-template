import typing as t

from dependency_injector.wiring import Provide, inject
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from src.containers import Container
from src.domain.auth.exceptions import CurrentUserInvalidCredentials
from src.domain.auth.request_user_service import RequestUserService
from src.domain.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


@inject
def get_current_user(
    token: t.Annotated[str, Depends(oauth2_scheme)],
    request_user_service: t.Annotated[
        RequestUserService, Depends(Provide[Container.request_user_service])
    ],
) -> User:
    try:
        current_user = request_user_service.get_current_user(token=token)
    except CurrentUserInvalidCredentials:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user
