from pydantic import BaseModel, Field


class AskPolicyRequest(BaseModel):
    question: str = Field(min_length=3, max_length=600)
    top_k: int = Field(default=3, ge=1, le=5)
