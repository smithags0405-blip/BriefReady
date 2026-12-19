
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Literal


class ProjectRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    project_name: str = Field(min_length=1, max_length=255)
    project_description: Optional[str] = Field(
        default=None,
        max_length=2000,
    )
    original_request: str = Field(min_length=1)
    request_id: Optional[int] = Field(default=None, gt=0)


class Requirement(BaseModel):
    category: str
    description: str
    status: Literal["Confirmed", "Unclear", "Missing"]
    evidence: Optional[str] = None


class VagueTerm(BaseModel):
    term: str
    explanation: str


class ChecklistItem(BaseModel):
    task: str
    status: str


class ClientQuestion(BaseModel):
    question: str
    priority: Literal["High", "Medium", "Low"]


class ScoreBreakdown(BaseModel):
    category: str
    score: float = Field(ge=0)
    max_score: float = Field(ge=0)
    reason: str


class ProjectBrief(BaseModel):
    project_name: str
    features: List[str]
    deliverables: List[str]
    constraints: List[str]
    dates: List[str]
    responsibilities: List[str]
    unresolved_fields: List[str]


class Risk(BaseModel):
    title: str
    description: str
    severity: Literal["High", "Medium", "Low"]
    related_requirements: List[str]
    suggested_action: str


class Scope(BaseModel):
    included: List[str]
    excluded: List[str]
    undecided: List[str]


class Readiness(BaseModel):
    status: Literal["Ready", "Almost Ready", "Not Ready"]
    readiness_score: float = Field(ge=0, le=100)
    blockers: List[str]
    recommendations: List[str]


class AnalysisResponse(BaseModel):
    original_request: str
    requirements: List[Requirement]
    vague_terms: List[VagueTerm]
    completeness_score: float = Field(ge=0, le=100)
    score_breakdown: List[ScoreBreakdown]
    brief: ProjectBrief
    checklist: List[ChecklistItem]
    client_questions: List[ClientQuestion]

    risks: List[Risk] = Field(default_factory=list)

    scope: Scope = Field(
        default_factory=lambda: Scope(
            included=[],
            excluded=[],
            undecided=[]
        )
    )

    readiness: Readiness = Field(
        default_factory=lambda: Readiness(
            status="Not Ready",
            readiness_score=0,
            blockers=[],
            recommendations=[]
        )
    )
