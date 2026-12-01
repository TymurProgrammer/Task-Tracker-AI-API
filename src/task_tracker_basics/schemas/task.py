from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TaskCreate(BaseModel):
    title: str
    description: str | None = None

class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    is_done: bool | None = None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None = None
    is_done: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TaskSummaryResponse(BaseModel):
    id: int
    summary: str
