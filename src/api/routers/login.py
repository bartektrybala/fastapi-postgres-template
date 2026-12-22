import typing as t

from dependency_injector.wiring import Closing, Provide, inject
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.containers import Container
from src.domain.auth.interface import AccesTokenData
from src.domain.auth.jwt_service import JWTTokenService
from src.domain.exceptions import MissingDbObject
from src.domain.password_service import PasswordService
from src.domain.repository import UserRepository

router = APIRouter()


class InputSchema(BaseModel):
    email: str
    password: str


class OutputSchema(BaseModel):
    access_token: str
    token_type: t.Literal["bearer"]


@router.post("/login")
@inject
async def login(
    credentials: InputSchema,
    user_repository: t.Annotated[
        UserRepository, Depends(Provide[Container.user_repository])
    ],
    password_service: t.Annotated[
        PasswordService, Depends(Provide[Container.password_service])
    ],
    jwt_service: t.Annotated[JWTTokenService, Depends(Provide[Container.jwt_service])],
    session: t.Annotated[Session, Depends(Closing[Provide[Container.session]])],
) -> OutputSchema:

    try:
        user = user_repository.get_by_email(email=credentials.email)
    except MissingDbObject:
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    is_valid = password_service.verify(
        plain_password=credentials.password,
        hashed_password=user.password_hash,
    )
    if not is_valid:
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    jwt_token = jwt_service.create_access_token(data=AccesTokenData(email=user.email))
    return OutputSchema(access_token=jwt_token.access_token, token_type="bearer")
