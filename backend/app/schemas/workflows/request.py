from typing import Literal

from pydantic import BaseModel, Field


class SubmitServiceRequest(BaseModel):
    student_id: str = "user-student-01"
    request_type: Literal["character_certificate", "transcript", "leave"] = "character_certificate"
    purpose: str = Field(
        default="Official institutional verification",
        min_length=3,
        max_length=500,
    )


class ApprovalDecisionRequest(BaseModel):
    approver_id: str
    decision: Literal["approved", "rejected"]
    remarks: str = Field(default="", max_length=500)
