
from sqlalchemy.orm import Session

from backened.app.db_models import ClientRequest, AnalysisResult


def save_analysis(db: Session, original_request: str, analysis_data: dict):
    try:
        # Save the original client request
        client_request = ClientRequest(
            original_request=original_request
        )

        db.add(client_request)
        db.flush()

        # Save the AI-generated analysis
        analysis_result = AnalysisResult(
            request_id=client_request.id,
            analysis_data=analysis_data
        )

        db.add(analysis_result)

        # Commit both records together
        db.commit()

        return client_request.id

    except Exception:
        db.rollback()
        raise
