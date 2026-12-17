from typing import Literal

from pydantic import BaseModel


class SwitchRoleRequest(BaseModel):
    role: Literal["student", "faculty", "staff", "admin"]
    user_id: str | None = None
