from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Quest(BaseModel):
    """
    Represents a single Quest, mirroring quest.schema.json.
    """
    id: str
    title: str
    description: str

class RunBase(BaseModel):
    """
    Base model for a Run, containing the core information.
    """
    quest_id: str
    loadout_id: str

class RunCreate(RunBase):
    """
    Model for creating a new Run.
    """
    pass

class Run(RunBase):
    """
    Represents a single run record from the database.
    """
    id: str
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True