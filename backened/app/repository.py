
from sqlalchemy import func
from sqlalchemy.orm import Session

from backened.app.db_models import ClientRequest, AnalysisResult


def save_analysis(
    db: Session,
    original_request: str,
    analysis_data: dict,
    request_id: int = None,
):
    """
    Save a new analysis or create the next version of an existing request.

    New request:
        Creates a ClientRequest and saves Version 1.

    Existing request:
        Preserves the original ClientRequest text and saves the
        revised submitted text inside that version's analysis_data.
    """
    try:
        if request_id is None:
            client_request = ClientRequest(
                original_request=original_request
            )
            db.add(client_request)
            db.flush()

            request_id = client_request.id
            version_number = 1

        else:
            # Lock the parent request to prevent concurrent version creation.
            client_request = (
                db.query(ClientRequest)
                .filter(ClientRequest.id == request_id)
                .with_for_update()
                .first()
            )

            if client_request is None:
                raise ValueError(
                    f"Client request {request_id} does not exist."
                )

            latest_version = (
                db.query(func.max(AnalysisResult.version_number))
                .filter(AnalysisResult.request_id == request_id)
                .scalar()
            )

            version_number = (latest_version or 0) + 1

        # Copy the data so the caller's dictionary is not modified.
        version_data = dict(analysis_data)
        version_data["original_request"] = original_request

        analysis_result = AnalysisResult(
            request_id=request_id,
            version_number=version_number,
            analysis_data=version_data,
        )

        db.add(analysis_result)
        db.commit()

        return {
    "request_id": request_id,
    "version_number": version_number,
}

    except Exception:
        db.rollback()
        raise


def get_analysis_version(
    db: Session,
    request_id: int,
    version_number: int,
):
    """Retrieve one specific analysis version."""
    return (
        db.query(AnalysisResult)
        .filter(
            AnalysisResult.request_id == request_id,
            AnalysisResult.version_number == version_number,
        )
        .first()
    )


def get_latest_analysis(db: Session, request_id: int):
    """Retrieve the latest analysis version for a request."""
    return (
        db.query(AnalysisResult)
        .filter(AnalysisResult.request_id == request_id)
        .order_by(AnalysisResult.version_number.desc())
        .first()
    )


def get_analysis_versions(db: Session, request_id: int):
    """Retrieve all analysis versions in ascending order."""
    return (
        db.query(AnalysisResult)
        .filter(AnalysisResult.request_id == request_id)
        .order_by(AnalysisResult.version_number.asc())
        .all()
    )


def get_client_request(db: Session, request_id: int):
    """Retrieve the original client request."""
    return (
        db.query(ClientRequest)
        .filter(ClientRequest.id == request_id)
        .first()
    )
