from pydantic import BaseModel

class EmailRequest(BaseModel):
    sender: str
    subject: str
    body: str