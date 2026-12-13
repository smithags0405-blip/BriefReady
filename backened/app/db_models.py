
from sqlalchemy import (
    Column,
    Integer,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func

from backened.app.database import Base


class ClientRequest(Base):
    __tablename__ = "client_requests"

    id = Column(Integer, primary_key=True, index=True)
    original_request = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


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

    version_number = Column(Integer, nullable=False)

    analysis_data = Column(JSONB, nullable=False)

    created_at = Column(DateTime, server_default=func.now())
