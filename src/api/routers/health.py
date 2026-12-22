import typing as t
from typing import Literal, TypedDict

from dependency_injector.wiring import Closing, Provide, inject
from fastapi import APIRouter
from fastapi.params import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.containers import Container

router = APIRouter()


class StatusOK(TypedDict):
    status: Literal["ok"]


@router.get("/health")
@inject
async def health(
    session: t.Annotated[Session, Depends(Closing[Provide[Container.session]])],
) -> StatusOK:
    result = session.execute(text("SELECT 1"))
    assert result.scalar() == 1, "Database connection failed"
    return {"status": "ok"}
