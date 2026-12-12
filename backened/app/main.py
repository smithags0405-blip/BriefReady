from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backened.app.models import ProjectRequest
from AI.analyzer import analyze_request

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
def analyze_project(request: ProjectRequest):

    if not request.original_request.strip():
        raise HTTPException(
            status_code=400,
            detail="Project request cannot be empty"
        )

    return analyze_request(request.original_request)