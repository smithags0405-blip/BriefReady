
import logging
import traceback

from sqlalchemy import func
from sqlalchemy.orm import Session

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from app.models import ProjectRequest
from AI.analyzer import analyze_request

from backened.app.database import get_db
from backened.app.auth import get_current_user
from backened.app.db_models import Project, ClientRequest
from backened.app.pdf_generator import generate_analysis_pdf

from backened.app.project_schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectArchiveRequest,
)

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
    return {"message": "Welcome to BriefReady Backend!"}


@app.get("/health")
def health_check():
    return {"status": "Backend is running"}


# ---------------- ANALYZE AND SAVE ----------------

@app.post("/analyze")
def analyze_project(
    request: ProjectRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if not request.original_request.strip():
        raise HTTPException(
            status_code=400,
            detail="Project request cannot be empty",
        )

    if not request.project_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Project name cannot be empty",
        )

    if request.request_id is not None:
        existing_request = get_client_request(
            db,
            request.request_id,
            current_user.id,
        )

        if existing_request is None:
            raise HTTPException(
                status_code=404,
                detail="Client request not found.",
            )

    try:
        analysis = analyze_request(request.original_request)

    except Exception:
        logging.exception("AI analysis failed")

        raise HTTPException(
            status_code=502,
            detail="AI analysis could not be generated.",
        )

    try:
        saved_data = save_analysis(
            db=db,
            original_request=request.original_request,
            analysis_data=analysis,
            user_id=current_user.id,
            project_name=request.project_name,
            project_description=request.project_description,
            request_id=request.request_id,
        )

        print("\n========== DATABASE SAVE SUCCESS ==========")
        print(f"Request ID: {saved_data.get('request_id')}")
        print(f"Project ID: {saved_data.get('project_id')}")
        print(f"Version: {saved_data.get('version_number')}")
        print("===========================================\n", flush=True)

        return {
            **analysis,
            **saved_data,
            "saved": True,
            "save_status": "saved",
            "save_message": "Analysis generated and saved successfully.",
        }

    except ValueError:
        print("\n========== SAVE VALIDATION ERROR ==========")
        traceback.print_exc()
        print("===========================================\n", flush=True)

        logging.exception("Analysis save validation failed")

        raise HTTPException(
            status_code=404,
            detail="Request not found or access denied.",
        )

    except Exception as e:
        print("\n========== DATABASE SAVE ERROR ==========")
        print(f"Error: {repr(e)}")
        traceback.print_exc()
        print("=========================================\n", flush=True)

        logging.exception("Database save failed")

        return {
            **analysis,
            "request_id": request.request_id,
            "project_id": None,
            "version_number": None,
            "saved": False,
            "save_status": "not_saved",
            "save_message": str(e),
        }


# ---------------- GET ORIGINAL REQUEST ----------------

@app.get("/requests/{request_id}")
def get_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    client_request = get_client_request(
        db, request_id, current_user.id
    )

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found.",
        )

    return {
        "request_id": client_request.id,
        "original_request": client_request.original_request,
        "created_at": client_request.created_at,
    }


# ---------------- GET ALL VERSIONS ----------------

@app.get("/requests/{request_id}/versions")
def get_all_versions(
    request_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    client_request = get_client_request(
        db, request_id, current_user.id
    )

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found.",
        )

    versions = get_analysis_versions(
        db, request_id, current_user.id
    )

    return {
        "request_id": request_id,
        "total_versions": len(versions),
        "versions": [
            {
                **version.analysis_data,
                "request_id": version.request_id,
                "version_number": version.version_number,
                "created_at": version.created_at,
            }
            for version in versions
        ],
    }


# ---------------- GET LATEST VERSION ----------------

@app.get("/requests/{request_id}/latest")
def get_latest_version(
    request_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    client_request = get_client_request(
        db, request_id, current_user.id
    )

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found.",
        )

    version = get_latest_analysis(
        db, request_id, current_user.id
    )

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="No analysis versions found.",
        )

    return {
        **version.analysis_data,
        "request_id": version.request_id,
        "version_number": version.version_number,
        "created_at": version.created_at,
    }


# ---------------- GET A SPECIFIC VERSION ----------------

@app.get("/requests/{request_id}/versions/{version_number}")
def get_specific_version(
    request_id: int,
    version_number: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    client_request = get_client_request(
        db, request_id, current_user.id
    )

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found.",
        )

    version = get_analysis_version(
        db,
        request_id,
        version_number,
        current_user.id,
    )

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Requested analysis version not found.",
        )

    return {
        **version.analysis_data,
        "request_id": version.request_id,
        "version_number": version.version_number,
        "created_at": version.created_at,
    }


# ---------------- DOWNLOAD LATEST ANALYSIS PDF ----------------

@app.get("/requests/{request_id}/pdf")
def download_latest_analysis_pdf(
    request_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    client_request = get_client_request(
        db, request_id, current_user.id
    )

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found.",
        )

    version = get_latest_analysis(
        db, request_id, current_user.id
    )

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="No saved analysis found for this request.",
        )

    try:
        pdf_bytes = generate_analysis_pdf(
            analysis_data=version.analysis_data,
            request_id=version.request_id,
            version_number=version.version_number,
            created_at=version.created_at,
        )

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="BriefReady_Request_'
                    f'{request_id}_Latest.pdf"'
                )
            },
        )

    except Exception:
        logging.exception("Latest analysis PDF generation failed")
        raise HTTPException(
            status_code=500,
            detail="Could not generate the analysis PDF.",
        )


# ---------------- DOWNLOAD SPECIFIC VERSION PDF ----------------

@app.get("/requests/{request_id}/versions/{version_number}/pdf")
def download_specific_analysis_pdf(
    request_id: int,
    version_number: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    client_request = get_client_request(
        db, request_id, current_user.id
    )

    if client_request is None:
        raise HTTPException(
            status_code=404,
            detail="Client request not found.",
        )

    version = get_analysis_version(
        db,
        request_id,
        version_number,
        current_user.id,
    )

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Requested analysis version not found.",
        )

    try:
        pdf_bytes = generate_analysis_pdf(
            analysis_data=version.analysis_data,
            request_id=version.request_id,
            version_number=version.version_number,
            created_at=version.created_at,
        )

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="BriefReady_Request_'
                    f'{request_id}_Version_{version_number}.pdf"'
                )
            },
        )

    except Exception:
        logging.exception("Specific analysis PDF generation failed")
        raise HTTPException(
            status_code=500,
            detail="Could not generate the analysis PDF.",
        )


# ---------------- GET ALL USER PROJECTS ----------------

@app.get("/projects")
def get_user_projects(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    projects = (
        db.query(Project)
        .filter(Project.user_id == current_user.id)
        .order_by(Project.updated_at.desc())
        .all()
    )

    project_list = []

    for project in projects:
        request_id = (
            db.query(ClientRequest.id)
            .filter(ClientRequest.project_id == project.id)
            .order_by(ClientRequest.id.desc())
            .scalar()
        )

        project_list.append({
            "project_id": project.id,
            "request_id": request_id,
            "name": project.name,
            "description": project.description,
            "original_request": project.original_request,
            "readiness_status": project.readiness_status,
            "completeness_score": project.completeness_score,
            "is_archived": project.is_archived,
            "created_at": project.created_at,
            "updated_at": project.updated_at,
        })

    return {
        "total_projects": len(project_list),
        "projects": project_list,
    }


# ---------------- GET PROJECT DETAILS ----------------

@app.get("/projects/{project_id}")
def get_project_details(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    request_id = (
        db.query(ClientRequest.id)
        .filter(ClientRequest.project_id == project.id)
        .order_by(ClientRequest.id.desc())
        .scalar()
    )

    return {
        "project_id": project.id,
        "request_id": request_id,
        "name": project.name,
        "description": project.description,
        "original_request": project.original_request,
        "readiness_status": project.readiness_status,
        "completeness_score": project.completeness_score,
        "is_archived": project.is_archived,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
    }


# ---------------- CREATE PROJECT ----------------

@app.post("/projects", status_code=201)
def create_project(
    request: ProjectCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = Project(
        user_id=current_user.id,
        name=request.name,
        description=request.description,
        original_request=request.original_request,
        readiness_status="Not assessed",
        completeness_score=0,
        is_archived=False,
    )

    try:
        db.add(project)
        db.commit()
        db.refresh(project)

    except Exception:
        db.rollback()
        logging.exception("Project creation failed")
        raise HTTPException(
            status_code=500,
            detail="Could not create project.",
        )

    return {
        "message": "Project created successfully.",
        "project_id": project.id,
        "name": project.name,
    }


# ---------------- UPDATE PROJECT ----------------

@app.put("/projects/{project_id}")
def update_project(
    project_id: int,
    request: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    updates = request.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update.",
        )

    if "name" in updates:
        project.name = updates["name"]

    if "description" in updates:
        project.description = updates["description"]

    project.updated_at = func.now()

    try:
        db.commit()
        db.refresh(project)

    except Exception:
        db.rollback()
        logging.exception("Project update failed")
        raise HTTPException(
            status_code=500,
            detail="Could not update project.",
        )

    return {
        "message": "Project updated successfully.",
        "project_id": project.id,
        "name": project.name,
        "description": project.description,
    }


# ---------------- ARCHIVE / RESTORE PROJECT ----------------

@app.patch("/projects/{project_id}/archive")
def archive_project(
    project_id: int,
    request: ProjectArchiveRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    project.is_archived = request.is_archived
    project.updated_at = func.now()

    try:
        db.commit()
        db.refresh(project)

    except Exception:
        db.rollback()
        logging.exception("Project archive/restore failed")
        raise HTTPException(
            status_code=500,
            detail="Could not update project archive status.",
        )

    return {
        "message": (
            "Project archived successfully."
            if project.is_archived
            else "Project restored successfully."
        ),
        "project_id": project.id,
        "is_archived": project.is_archived,
    }
