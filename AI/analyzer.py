import os
import json
from dotenv import load_dotenv
from google import genai

from AI.prompts import SYSTEM_PROMPT, CHANGE_TRACKER_PROMPT

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set in .env")

client = genai.Client(api_key=api_key)


RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "original_request": {
            "type": "STRING"
        },
        "requirements": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "category": {"type": "STRING"},
                    "description": {"type": "STRING"},
                    "status": {
                        "type": "STRING",
                        "enum": ["Confirmed", "Unclear", "Missing"]
                    },
                    "evidence": {"type": "STRING"}
                },
                "required": [
                    "category",
                    "description",
                    "status",
                    "evidence"
                ]
            }
        },
        "vague_terms": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "term": {"type": "STRING"},
                    "explanation": {"type": "STRING"}
                },
                "required": ["term", "explanation"]
            }
        },
        "completeness_score": {
            "type": "NUMBER"
        },
        "score_breakdown": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "category": {"type": "STRING"},
                    "score": {"type": "NUMBER"},
                    "max_score": {"type": "NUMBER"},
                    "reason": {"type": "STRING"}
                },
                "required": [
                    "category",
                    "score",
                    "max_score",
                    "reason"
                ]
            }
        },
        "brief": {
            "type": "OBJECT",
            "properties": {
                "project_name": {"type": "STRING"},
                "features": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "deliverables": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "constraints": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "dates": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "responsibilities": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "unresolved_fields": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                }
            },
            "required": [
                "project_name",
                "features",
                "deliverables",
                "constraints",
                "dates",
                "responsibilities",
                "unresolved_fields"
            ]
        },
        "checklist": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "task": {"type": "STRING"},
                    "status": {"type": "STRING"}
                },
                "required": ["task", "status"]
            }
        },
        "client_questions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "question": {"type": "STRING"},
                    "priority": {
                        "type": "STRING",
                        "enum": ["High", "Medium", "Low"]
                    }
                },
                "required": ["question", "priority"]
            }
        },
        "risks": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "description": {"type": "STRING"},
                    "severity": {
                        "type": "STRING",
                        "enum": ["High", "Medium", "Low"]
                    },
                    "related_requirements": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"}
                    },
                    "suggested_action": {"type": "STRING"}
                },
                "required": [
                    "title",
                    "description",
                    "severity",
                    "related_requirements",
                    "suggested_action"
                ]
            }
        },
        "scope": {
            "type": "OBJECT",
            "properties": {
                "included": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "excluded": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "undecided": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                }
            },
            "required": [
                "included",
                "excluded",
                "undecided"
            ]
        },
        "readiness": {
            "type": "OBJECT",
            "properties": {
                "status": {
                    "type": "STRING",
                    "enum": ["Ready", "Almost Ready", "Not Ready"]
                },
                "readiness_score": {
                    "type": "NUMBER"
                },
                "blockers": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                },
                "recommendations": {
                    "type": "ARRAY",
                    "items": {"type": "STRING"}
                }
            },
            "required": [
                "status",
                "readiness_score",
                "blockers",
                "recommendations"
            ]
        }
    },
    "required": [
        "original_request",
        "requirements",
        "vague_terms",
        "completeness_score",
        "score_breakdown",
        "brief",
        "checklist",
        "client_questions",
        "risks",
        "scope",
        "readiness"
    ]
}


def analyze_request(client_request):
    if not client_request or not client_request.strip():
        raise ValueError("Client request cannot be empty.")

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=client_request,
        config={
            "system_instruction": SYSTEM_PROMPT,
            "response_mime_type": "application/json",
            "response_schema": RESPONSE_SCHEMA,
        }
    )

    result = json.loads(response.text)

    return result


CHANGE_TRACKER_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "added": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        },
        "removed": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        },
        "modified": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "requirement": {"type": "STRING"},
                    "old_value": {"type": "STRING"},
                    "new_value": {"type": "STRING"},
                    "change_description": {"type": "STRING"}
                },
                "required": [
                    "requirement",
                    "old_value",
                    "new_value",
                    "change_description"
                ]
            }
        },
        "unchanged": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        },
        "change_summary": {
            "type": "STRING"
        }
    },
    "required": [
        "added",
        "removed",
        "modified",
        "unchanged",
        "change_summary"
    ]
}


def compare_requirements(version_1, version_2):
    if not version_1 or not version_2:
        raise ValueError("Both version_1 and version_2 are required.")

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=json.dumps({
            "version_1": {
                "requirements": version_1
            },
            "version_2": {
                "requirements": version_2
            }
        }),
        config={
            "system_instruction": CHANGE_TRACKER_PROMPT,
            "response_mime_type": "application/json",
            "response_schema": CHANGE_TRACKER_SCHEMA,
        }
    )

    result = json.loads(response.text)

    return result
