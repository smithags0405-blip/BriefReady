
from pydantic import BaseModel
from typing import List, Optional, Literal


# 1. Input received from the frontend
class ProjectRequest(BaseModel):
    original_request: str


# 2. Individual requirement
class Requirement(BaseModel):
    category: str
    description: str
    status: Literal["Confirmed", "Unclear", "Missing"]
    evidence: Optional[str] = None


# 3. Vague words detected
class VagueTerm(BaseModel):
    term: str
    explanation: str


# 4. Checklist item
class ChecklistItem(BaseModel):
    task: str
    status: str


# 5. Generated client question
class ClientQuestion(BaseModel):
    question: str
    priority: Literal["High", "Medium", "Low"]


# 6. Score breakdown for each category
class ScoreBreakdown(BaseModel):
    category: str
    score: float
    max_score: float
    reason: str


# 7. Editable project brief
class ProjectBrief(BaseModel):
    project_name: str
    features: List[str]
    deliverables: List[str]
    constraints: List[str]
    dates: List[str]
    responsibilities: List[str]
    unresolved_fields: List[str]


# 8. Complete analysis returned to frontend
class AnalysisResponse(BaseModel):
    original_request: str
    requirements: List[Requirement]
    vague_terms: List[VagueTerm]
    completeness_score: float
    score_breakdown: List[ScoreBreakdown]
    brief: ProjectBrief
    checklist: List[ChecklistItem]
    client_questions: List[ClientQuestion]
