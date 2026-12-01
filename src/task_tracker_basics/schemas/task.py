from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    is_done: bool | None = None

    @field_validator("title", "is_done")
    @classmethod
    def not_null_if_provided(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value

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
