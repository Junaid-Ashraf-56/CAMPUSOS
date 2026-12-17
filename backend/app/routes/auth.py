from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.interactors.auth.switch_role import SwitchRoleInteractor
from app.schemas.auth.request import SwitchRoleRequest
from app.schemas.auth.response import SwitchRoleResponse, UserPersonaResponse

router = APIRouter(prefix="/api/auth", tags=["Auth & Personas"])


@router.get("/personas", response_model=list[UserPersonaResponse])
def list_personas(db: Session = Depends(get_db)) -> list[UserPersonaResponse]:
    return SwitchRoleInteractor(db).list_primary_personas()


@router.post("/switch-role", response_model=SwitchRoleResponse)
def switch_role(
    payload: SwitchRoleRequest, db: Session = Depends(get_db)
) -> SwitchRoleResponse:
    return SwitchRoleInteractor(db).execute(payload)
