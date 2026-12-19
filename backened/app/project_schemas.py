
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: Optional[str] = Field(
        default=None,
        max_length=2000
    )
    original_request: str = Field(
        min_length=10,
        max_length=10000
    )


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=255
    )
    description: Optional[str] = Field(
        default=None,
        max_length=2000
    )


class ProjectResponse(BaseModel):
    project_id: int
    name: str
    description: Optional[str]
    original_request: str
    readiness_status: str
    completeness_score: float
    is_archived: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectArchiveRequest(BaseModel):
    is_archived: bool
