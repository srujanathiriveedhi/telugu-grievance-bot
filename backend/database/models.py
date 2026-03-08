import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Ticket(Base):
    __tablename__ = "tickets"

    id              = Column(String,   primary_key=True, default=lambda: str(uuid.uuid4()))
    grievance_text  = Column(Text,     nullable=False)
    department_id   = Column(Integer,  nullable=True)
    department_name = Column(String,   nullable=True)
    officer_id      = Column(String,   nullable=True)
    officer_name    = Column(String,   nullable=True)
    officer_contact = Column(String,   nullable=True)
    designation     = Column(String,   nullable=True)
    status          = Column(String,   default="open")
    agent_log       = Column(JSON,     default=list)
    created_at      = Column(DateTime, default=datetime.utcnow)