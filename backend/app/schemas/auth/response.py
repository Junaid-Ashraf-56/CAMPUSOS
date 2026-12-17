from pydantic import BaseModel, ConfigDict


class UserPersonaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    role: str
    department: str
    student_roll_no: str | None = None
    fee_cleared: bool
    disciplinary_clear: bool


class SwitchRoleResponse(BaseModel):
    active_user: UserPersonaResponse
    available_personas: list[UserPersonaResponse]
