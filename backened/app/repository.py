
from sqlalchemy import func, and_, or_
from sqlalchemy.orm import Session

from backened.app.db_models import (
    Project,
    ClientRequest,
    AnalysisResult,
)


def get_readiness_status(analysis_data: dict) -> str:
    readiness = analysis_data.get("readiness")

    if isinstance(readiness, dict):
        status = (
            readiness.get("status")
            or readiness.get("overall_status")
            or readiness.get("label")
        )
        return str(status) if status else "Not assessed"

    if isinstance(readiness, str) and readiness.strip():
        return readiness.strip()

    return "Not assessed"


def get_completeness_score(analysis_data: dict) -> float:
    try:
        return float(analysis_data.get("completeness_score") or 0)
    except (TypeError, ValueError):
        return 0.0


def _ownership_filter(user_id: int):
    """
    Linked requests:
        Ownership is checked through Project.user_id.

    Legacy requests:
        Ownership is checked through ClientRequest.user_id.
    """
    return or_(
        Project.user_id == user_id,
        and_(
            ClientRequest.project_id.is_(None),
            ClientRequest.user_id == user_id,
        ),
    )


def save_analysis(
    db: Session,
    original_request: str,
    analysis_data: dict,
    user_id: int,
    project_name: str,
    project_description: str = None,
    request_id: int = None,
):
    try:
        readiness_status = get_readiness_status(analysis_data)
        completeness_score = get_completeness_score(analysis_data)

        # -------------------------------------------------
        # NEW PROJECT: Create Project and ClientRequest.
        # -------------------------------------------------
        if request_id is None:

            project = Project(
                user_id=user_id,
                name=project_name,
                description=project_description,
                original_request=original_request,
                readiness_status=readiness_status,
                completeness_score=completeness_score,
                is_archived=False,
            )

            db.add(project)
            db.flush()

            client_request = ClientRequest(
                original_request=original_request,
                user_id=user_id,
                project_id=project.id,
            )

            db.add(client_request)
            db.flush()

            request_id = client_request.id
            version_number = 1

        # -------------------------------------------------
        # EXISTING REQUEST: Save a new analysis version.
        # -------------------------------------------------
        else:

            # Lock only ClientRequest. Do not outer-join
            # Project in a query that uses FOR UPDATE.
            client_request = (
                db.query(ClientRequest)
                .filter(
                    ClientRequest.id == request_id
                )
                .with_for_update()
                .first()
            )

            if client_request is None:
                raise ValueError(
                    "Request not found or access denied."
                )

            # Check project ownership separately.
            if client_request.project_id is not None:

                project = (
                    db.query(Project)
                    .filter(
                        Project.id == client_request.project_id,
                        Project.user_id == user_id,
                    )
                    .with_for_update()
                    .first()
                )

                if project is None:
                    raise ValueError(
                        "Project not found or access denied."
                    )

            else:
                # Legacy projectless request:
                # verify request ownership before attaching it.
                if client_request.user_id != user_id:
                    raise ValueError(
                        "Request not found or access denied."
                    )

                project = Project(
                    user_id=user_id,
                    name=project_name,
                    description=project_description,
                    original_request=original_request,
                    readiness_status=readiness_status,
                    completeness_score=completeness_score,
                    is_archived=False,
                )

                db.add(project)
                db.flush()

                client_request.project_id = project.id

            # The ClientRequest lock serializes version
            # creation for this request.
            latest_version = (
                db.query(func.max(AnalysisResult.version_number))
                .filter(
                    AnalysisResult.request_id == request_id
                )
                .scalar()
            )

            version_number = (latest_version or 0) + 1

            # Update existing project details.
            project.name = project_name

            if project_description is not None:
                project.description = project_description

            client_request.original_request = original_request

        # -------------------------------------------------
        # UPDATE PROJECT STATUS AND SCORE.
        # -------------------------------------------------
        project.original_request = original_request
        project.readiness_status = readiness_status
        project.completeness_score = completeness_score
        project.last_accessed_at = func.now()

        # -------------------------------------------------
        # SAVE ANALYSIS VERSION.
        # -------------------------------------------------
        version_data = dict(analysis_data)
        version_data["original_request"] = original_request

        analysis_result = AnalysisResult(
            request_id=request_id,
            project_id=project.id,
            version_number=version_number,
            analysis_data=version_data,
            completeness_score=completeness_score,
            readiness_status=readiness_status,
        )

        db.add(analysis_result)
        db.commit()

        return {
            "request_id": request_id,
            "project_id": project.id,
            "version_number": version_number,
        }

    except Exception:
        db.rollback()
        raise


def get_client_request(
    db: Session,
    request_id: int,
    user_id: int,
):
    return (
        db.query(ClientRequest)
        .outerjoin(
            Project,
            ClientRequest.project_id == Project.id,
        )
        .filter(
            ClientRequest.id == request_id,
            _ownership_filter(user_id),
        )
        .first()
    )


def get_analysis_version(
    db: Session,
    request_id: int,
    version_number: int,
    user_id: int,
):
    return (
        db.query(AnalysisResult)
        .join(
            ClientRequest,
            AnalysisResult.request_id == ClientRequest.id,
        )
        .outerjoin(
            Project,
            ClientRequest.project_id == Project.id,
        )
        .filter(
            ClientRequest.id == request_id,
            AnalysisResult.version_number == version_number,
            _ownership_filter(user_id),
        )
        .first()
    )


def get_latest_analysis(
    db: Session,
    request_id: int,
    user_id: int,
):
    return (
        db.query(AnalysisResult)
        .join(
            ClientRequest,
            AnalysisResult.request_id == ClientRequest.id,
        )
        .outerjoin(
            Project,
            ClientRequest.project_id == Project.id,
        )
        .filter(
            ClientRequest.id == request_id,
            _ownership_filter(user_id),
        )
        .order_by(AnalysisResult.version_number.desc())
        .first()
    )


def get_analysis_versions(
    db: Session,
    request_id: int,
    user_id: int,
):
    return (
        db.query(AnalysisResult)
        .join(
            ClientRequest,
            AnalysisResult.request_id == ClientRequest.id,
        )
        .outerjoin(
            Project,
            ClientRequest.project_id == Project.id,
        )
        .filter(
            ClientRequest.id == request_id,
            _ownership_filter(user_id),
        )
        .order_by(AnalysisResult.version_number.desc())
        .all()
    )
