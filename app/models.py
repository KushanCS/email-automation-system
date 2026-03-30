from sqlalchemy import Column, Integer, String, Text
from app.database import Base

class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    sender = Column(String)
    subject = Column(String)
    body = Column(Text)
    status = Column(String)
    summary = Column(Text)
    type = Column(String)