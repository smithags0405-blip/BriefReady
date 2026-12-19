
from sqlalchemy import func, and_, or_
from sqlalchemy.orm import Session

from backened.app.db_models import (
    Project,
    ClientRequest,
    AnalysisResult,
)


def get_project_name(original_request: str) -> str:
    first_line = original_request.strip().splitlines()[0]
    return first_line[:255] or "Untitled Project"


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
        When project_id is NULL, ownership is checked
        through ClientRequest.user_id.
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
    request_id: int = None,
):
    try:
        # Create a new project and request.
        if request_id is None:
            project = Project(
                user_id=user_id,
                name=get_project_name(original_request),
                description=None,
                original_request=original_request,
                readiness_status=get_readiness_status(analysis_data),
                completeness_score=get_completeness_score(analysis_data),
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

        else:
            # Verify ownership and lock the request.
            client_request = (
                db.query(ClientRequest)
                .outerjoin(
                    Project,
                    ClientRequest.project_id == Project.id,
                )
                .filter(
                    ClientRequest.id == request_id,
                    _ownership_filter(user_id),
                )
                .with_for_update()
                .first()
            )

            if client_request is None:
                raise ValueError("Request not found or access denied.")

            # Find its existing project.
            project = None

            if client_request.project_id is not None:
                project = (
                    db.query(Project)
                    .filter(
                        Project.id == client_request.project_id,
                        Project.user_id == user_id,
                    )
                    .first()
                )

                if project is None:
                    raise ValueError("Project not found or access denied.")

            else:
                # Attach an older projectless request to a new project.
                project = Project(
                    user_id=user_id,
                    name=get_project_name(original_request),
                    description=None,
                    original_request=original_request,
                    readiness_status=get_readiness_status(analysis_data),
                    completeness_score=get_completeness_score(analysis_data),
                    is_archived=False,
                )

                db.add(project)
                db.flush()

                client_request.project_id = project.id

            latest_version = (
                db.query(func.max(AnalysisResult.version_number))
                .filter(AnalysisResult.request_id == request_id)
                .scalar()
            )

            version_number = (latest_version or 0) + 1

        # Update project information.
        project.readiness_status = get_readiness_status(analysis_data)
        project.completeness_score = get_completeness_score(analysis_data)
        project.last_accessed_at = func.now()

        # Preserve the original request in the analysis JSON.
        version_data = dict(analysis_data)
        version_data["original_request"] = original_request

        analysis_result = AnalysisResult(
            request_id=request_id,
            project_id=project.id,
            version_number=version_number,
            analysis_data=version_data,
            completeness_score=get_completeness_score(analysis_data),
            readiness_status=get_readiness_status(analysis_data),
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
