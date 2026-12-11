# BriefReady – Project Documentation

## 1. Introduction

BriefReady is an AI-powered platform designed to convert incomplete, unclear, or vague client requests into structured and understandable project briefs.

It helps developers understand what clients actually need before starting a project.

## 2. Problem Statement

Clients often describe their project ideas using incomplete or unclear sentences.

For example:
"Build me a website that looks attractive."

This request does not explain:
- What type of website is required.
- What features should be included.
- Who the target audience is.
- What design preferences the client has.

As a result, developers may misunderstand the requirements, leading to confusion, rework, and delays.

## 3. Proposed Solution

BriefReady analyzes the client's input using AI and organizes the information into different categories.

The system identifies:

1. Confirmed Requirements – Details clearly mentioned by the client.
2. Unclear Requirements – Details that need further explanation.
3. Missing Requirements – Important information not provided.
4. Vague Words – Words such as attractive, simple, modern, or fast that need clarification.
5. Clarification Questions – Questions that help collect missing information.
6. Suggested Deliverables – Possible project outputs that should be confirmed with the client.
7. Project Brief – A structured summary of the project requirements.

## 4. Objectives

- Understand incomplete client requests.
- Identify unclear and missing requirements.
- Generate relevant clarification questions.
- Reduce communication gaps between clients and developers.
- Generate editable project briefs.
- Improve project planning and requirement gathering.

## 5. System Workflow

1. Client enters a project description.
2. Frontend sends the input to the backend.
3. Backend processes the request and communicates with the AI module.
4. AI analyzes the request.
5. Analysis results are returned to the frontend.
6. The frontend displays the organized requirements.
7. Client or developer reviews and edits the generated brief.
8. The final brief can be copied and, if supported, saved.

## 6. Technologies Used

| Component | Technology |
|---|---|
| Frontend | React.js |
| Frontend Development Tool | Vite |
| Backend | Python FastAPI |
| AI/NLP | To be confirmed |
| Database | To be confirmed |
| Version Control | Git and GitHub |

## 7. Team Responsibilities

| Team Member | Responsibility |
|---|---|
| Smitha | Frontend development |
| Navya | Backend development |
| Harika | AI/NLP development |
| Tanya | Database design, testing and documentation |

## 8. Expected Outcome

The expected outcome is a working platform that transforms vague client requests into organized project requirements and an editable project brief.

## 9. Current Project Status

The project is currently under development. Individual modules are being developed and will be integrated and tested before the final demonstration.