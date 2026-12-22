import typing
import uuid

from dependency_injector.wiring import Closing, Provide, inject
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from src.containers import Container
from src.domain.exceptions import UserAlreadyExists
from src.domain.repository import UserRepository

router = APIRouter()


class InputSchema(BaseModel):
    email: str
    password: str


class OutputSchema(BaseModel):
    id: uuid.UUID
    email: EmailStr


@router.post("/register", status_code=201)
@inject
async def register(
    data: InputSchema,
    user_repository: typing.Annotated[
        UserRepository, Depends(Provide[Container.user_repository])
    ],
    session: typing.Annotated[Session, Depends(Closing[Provide[Container.session]])],
) -> OutputSchema:
    try:
        created_user = user_repository.create_user(
            email=data.email,
            password=data.password,
        )
    except UserAlreadyExists:
        raise HTTPException(
            status_code=400, detail="User with this email already exists"
        )

    session.commit()
    return OutputSchema(id=created_user.id, email=created_user.email)
