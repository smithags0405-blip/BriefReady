import logging
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.models import ProjectRequest
from AI.analyzer import analyze_request

from backened.app.database import get_db
from backened.app.repository import save_analysis


app = FastAPI(title="BriefReady API")


# Allow frontend applications to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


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

    # Step 1: Get AI analysis from Gemini
    analysis = analyze_request(request.original_request)

    # Step 2: Save the original request and AI analysis in PostgreSQL
    try:
        save_analysis(
            db,
            request.original_request,
            analysis
        )
    except Exception:
        logging.exception("Database save failed")
        raise HTTPException(
            status_code=500,
            detail="Analysis was generated, but could not be saved to the database."
        )

    # Step 3: Return the analysis to the frontend
    return analysis
