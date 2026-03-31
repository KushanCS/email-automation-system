from typing import Optional

from pydantic import BaseModel, Field


class EmailRequest(BaseModel):
    gmail_id: str = Field(..., min_length=1)
    sender: str = Field(..., min_length=1)
    subject: str = Field(..., min_length=1)
    body: str = Field(default="")


class EmailResponse(BaseModel):
    status: str
    summary: Optional[str] = None
    type: str
