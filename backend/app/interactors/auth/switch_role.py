from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.repositories.users import UserRepository
from app.schemas.auth.request import SwitchRoleRequest
from app.schemas.auth.response import SwitchRoleResponse, UserPersonaResponse

PRIMARY_PERSONA_IDS = {
    "student": "user-student-01",
    "faculty": "user-faculty-01",
    "staff": "user-registrar-01",
    "admin": "user-admin-01",
}


class SwitchRoleInteractor:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)

    def execute(self, payload: SwitchRoleRequest) -> SwitchRoleResponse:
        target = None
        if payload.user_id:
            target = self.user_repo.get_by_id(payload.user_id)
        if target is None:
            preferred_id = PRIMARY_PERSONA_IDS.get(payload.role)
            if preferred_id:
                target = self.user_repo.get_by_id(preferred_id)
        if target is None:
            target = self.user_repo.get_first_by_role(payload.role)
        if target is None:
            raise HTTPException(status_code=404, detail=f"No demo user found for role '{payload.role}'")

        personas = self.list_primary_personas()
        return SwitchRoleResponse(
            active_user=UserPersonaResponse.model_validate(target),
            available_personas=personas,
        )

    def list_primary_personas(self) -> list[UserPersonaResponse]:
        personas: list[UserPersonaResponse] = []
        for role, uid in PRIMARY_PERSONA_IDS.items():
            user = self.user_repo.get_by_id(uid) or self.user_repo.get_first_by_role(role)
            if user:
                personas.append(UserPersonaResponse.model_validate(user))
        return personas
