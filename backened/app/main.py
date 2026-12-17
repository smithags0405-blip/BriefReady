
import logging
from fastapi.responses import Response

from backened.app.pdf_generator import generate_analysis_pdf
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.models import ProjectRequest
from AI.analyzer import analyze_request

from backened.app.database import get_db
from backened.app.repository import (
    save_analysis,
    get_client_request,
    get_analysis_versions,
    get_analysis_version,
    get_latest_analysis,
)

from backened.app.auth_routes import router as auth_router


app = FastAPI(title="BriefReady API")

app.include_router(auth_router)


logging.basicConfig(level=logging.INFO)


# Allow frontend applications to communicate with the backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------- HOME AND HEALTH ----------------

@app.get("/")
def home():
    return {
        "message": "Welcome to BriefReady Backend!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Backend is running"
    }


# ---------------- ANALYZE AND SAVE ----------------

@app.post("/analyze")
def analyze_project(
    request: ProjectRequest,
    db: Session = Depends(get_db)
):
    if not request.original_request.strip():
        raise HTTPException(
            status_code=400,
            detail="Project request cannot be empty"
        )

    # Step 1: Generate AI analysis.
    try:
        analysis = analyze_request(request.original_request)

    except Exception:
        logging.exception("AI analysis failed")
        raise HTTPException(
            status_code=502,
            detail="AI analysis could not be generated."
        )

    # Step 2: Try saving the analysis to the database.
    try:
        saved_data = save_analysis(
            db=db,
            original_request=request.original_request,
            analysis_data=analysis,
            request_id=request.request_id
        )

        # Database save succeeded.
        return {
            **analysis,
            **saved_data,
            "saved": True,
            "save_status": "saved",
            "save_message": "Analysis generated and saved successfully."
        }

    except Exception:
        # Log the database error without losing the AI analysis.
        logging.exception("Database save failed")

        # Return generated analysis even if database saving fails.
        return {
            **analysis,
            "saved": False,
            "save_status": "not_saved",
            "save_message": (
                "Analysis generated successfully, "
                "but could not be saved to the database."
            )
        }


# ---------------- GET ORIGINAL REQUEST ----------------

@app.get("/requests/{request_id}")
def get_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    client_request = get_client_request(db, request_id)

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found."
        )

    return {
        "request_id": client_request.id,
        "original_request": client_request.original_request,
        "created_at": client_request.created_at
    }


# ---------------- GET ALL VERSIONS ----------------

@app.get("/requests/{request_id}/versions")
def get_all_versions(
    request_id: int,
    db: Session = Depends(get_db)
):
    client_request = get_client_request(db, request_id)

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found."
        )

    versions = get_analysis_versions(db, request_id)

    return {
        "request_id": request_id,
        "total_versions": len(versions),
        "versions": [
            {
                **version.analysis_data,
                "request_id": version.request_id,
                "version_number": version.version_number,
                "created_at": version.created_at
            }
            for version in versions
        ]
    }


# ---------------- GET LATEST VERSION ----------------

@app.get("/requests/{request_id}/latest")
def get_latest_version(
    request_id: int,
    db: Session = Depends(get_db)
):
    client_request = get_client_request(db, request_id)

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found."
        )

    version = get_latest_analysis(db, request_id)

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="No analysis versions found."
        )

    return {
        **version.analysis_data,
        "request_id": version.request_id,
        "version_number": version.version_number,
        "created_at": version.created_at
    }


# ---------------- GET A SPECIFIC VERSION ----------------

@app.get("/requests/{request_id}/versions/{version_number}")
def get_specific_version(
    request_id: int,
    version_number: int,
    db: Session = Depends(get_db)
):
    client_request = get_client_request(db, request_id)

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found."
        )

    version = get_analysis_version(
        db,
        request_id,
        version_number
    )

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Requested analysis version not found."
        )

    return {
        **version.analysis_data,
        "request_id": version.request_id,
        "version_number": version.version_number,
        "created_at": version.created_at
    }

# ---------------- DOWNLOAD LATEST ANALYSIS PDF ----------------

@app.get("/requests/{request_id}/pdf")
def download_latest_analysis_pdf(
    request_id: int,
    db: Session = Depends(get_db)
):
    client_request = get_client_request(db, request_id)

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found."
        )

    version = get_latest_analysis(db, request_id)

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="No saved analysis found for this request."
        )

    try:
        pdf_bytes = generate_analysis_pdf(
            analysis_data=version.analysis_data,
            request_id=version.request_id,
            version_number=version.version_number,
            created_at=version.created_at
        )

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="BriefReady_Request_'
                    f'{request_id}_Latest.pdf"'
                )
            }
        )

    except Exception:
        logging.exception("Latest analysis PDF generation failed")
        raise HTTPException(
            status_code=500,
            detail="Could not generate the analysis PDF."
        )


# ---------------- DOWNLOAD SPECIFIC VERSION PDF ----------------

@app.get("/requests/{request_id}/versions/{version_number}/pdf")
def download_specific_analysis_pdf(
    request_id: int,
    version_number: int,
    db: Session = Depends(get_db)
):
    client_request = get_client_request(db, request_id)

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found."
        )

    version = get_analysis_version(
        db,
        request_id,
        version_number
    )

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Requested analysis version not found."
        )

    try:
        pdf_bytes = generate_analysis_pdf(
            analysis_data=version.analysis_data,
            request_id=version.request_id,
            version_number=version.version_number,
            created_at=version.created_at
        )

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="BriefReady_Request_'
                    f'{request_id}_Version_{version_number}.pdf"'
                )
            }
        )

    except Exception:
        logging.exception("Specific analysis PDF generation failed")
        raise HTTPException(
            status_code=500,
            detail="Could not generate the analysis PDF."
        )

