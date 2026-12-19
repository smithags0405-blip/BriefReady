
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    Boolean,
    Float,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func

from backened.app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(320), nullable=False, unique=True, index=True)
    password_hash = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(),
        onupdate=func.now(), nullable=False
    )


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    original_request = Column(Text, nullable=False)
    readiness_status = Column(String, nullable=False)
    completeness_score = Column(Float, nullable=False)
    is_archived = Column(Boolean, nullable=False)
    last_accessed_at = Column(DateTime, server_default=func.now(), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(),
        onupdate=func.now(), nullable=False
    )


class ClientRequest(Base):
    __tablename__ = "client_requests"

    id = Column(Integer, primary_key=True, index=True)
    original_request = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=True,
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    __table_args__ = (
        UniqueConstraint(
            "request_id",
            "version_number",
            name="uq_analysis_request_version",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(
        Integer,
        ForeignKey("client_requests.id", ondelete="CASCADE"),
        nullable=False,
    )
    analysis_data = Column(JSONB, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    version_number = Column(Integer, nullable=False)

    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=True,
    )
    source = Column(String, nullable=False, server_default="initial")
    ai_provider = Column(String, nullable=True)
    parent_version_number = Column(Integer, nullable=True)
    completeness_score = Column(Float, nullable=True)
    readiness_status = Column(String, nullable=True)


class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_results.id", ondelete="CASCADE"),
        nullable=False,
    )
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    category = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String, nullable=False)
    evidence = Column(Text, nullable=True)
    source_type = Column(String, nullable=False)
    notes = Column(Text, nullable=True)
    sort_order = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(),
        onupdate=func.now(), nullable=False
    )


class ChecklistItem(Base):
    __tablename__ = "checklist_items"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_results.id", ondelete="CASCADE"),
        nullable=False,
    )
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    task = Column(Text, nullable=False)
    status = Column(String, nullable=False)
    is_completed = Column(Boolean, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(),
        onupdate=func.now(), nullable=False
    )


class ClarificationQuestion(Base):
    __tablename__ = "clarification_questions"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_results.id", ondelete="CASCADE"),
        nullable=False,
    )
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    question = Column(Text, nullable=False)
    priority = Column(String, nullable=False)
    is_resolved = Column(Boolean, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)


class ClarificationAnswer(Base):
    __tablename__ = "clarification_answers"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(
        Integer,
        ForeignKey("clarification_questions.id", ondelete="CASCADE"),
        nullable=False,
    )
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    answer_text = Column(Text, nullable=False)
    is_client_confirmed = Column(Boolean, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(),
        onupdate=func.now(), nullable=False
    )


class ProjectBrief(Base):
    __tablename__ = "project_briefs"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "version_number",
            name="uq_brief_project_version",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    analysis_id = Column(
        Integer,
        ForeignKey("analysis_results.id", ondelete="SET NULL"),
        nullable=True,
    )
    version_number = Column(Integer, nullable=False)
    ai_generated_brief = Column(JSONB, nullable=False)
    edited_brief = Column(JSONB, nullable=False)
    rendered_text = Column(Text, nullable=True)
    is_edited = Column(Boolean, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(),
        onupdate=func.now(), nullable=False
    )
