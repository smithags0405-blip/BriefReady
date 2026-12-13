
import os
import json
import re
import logging

from dotenv import load_dotenv
from google import genai
from groq import Groq

from AI.prompts import SYSTEM_PROMPT, CHANGE_TRACKER_PROMPT


# =========================================================
# ENVIRONMENT VARIABLES AND API CLIENTS
# =========================================================

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY is not set in .env")

client = genai.Client(api_key=gemini_api_key)

groq_client = (
    Groq(api_key=groq_api_key)
    if groq_api_key
    else None
)

GEMINI_MODEL = "gemini-3.8-flash"
GROQ_MODEL = "openai/gpt-oss-20b"

logger = logging.getLogger(__name__)


# =========================================================
# GEMINI RESPONSE SCHEMA
# =========================================================

RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "original_request": {"type": "STRING"},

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

        "completeness_score": {"type": "NUMBER"},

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
            "required": ["included", "excluded", "undecided"]
        },

        "readiness": {
            "type": "OBJECT",
            "properties": {
                "status": {
                    "type": "STRING",
                    "enum": ["Ready", "Almost Ready", "Not Ready"]
                },
                "readiness_score": {"type": "NUMBER"},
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


# =========================================================
# CONVERT GEMINI SCHEMA TO GROQ STRICT JSON SCHEMA
# =========================================================

def convert_to_groq_schema(schema):

    if isinstance(schema, list):
        return [
            convert_to_groq_schema(item)
            for item in schema
        ]

    if not isinstance(schema, dict):
        return schema

    converted = {
        key: convert_to_groq_schema(value)
        for key, value in schema.items()
    }

    if isinstance(converted.get("type"), str):
        converted["type"] = converted["type"].lower()

    if converted.get("type") == "object":

        properties = converted.get("properties", {})

        converted["required"] = list(properties.keys())
        converted["additionalProperties"] = False

    return converted


GROQ_RESPONSE_SCHEMA = convert_to_groq_schema(RESPONSE_SCHEMA)


# =========================================================
# RULE-BASED FALLBACK ANALYSIS
# =========================================================

def fallback_analysis(client_request):

    text = client_request.strip()
    lower = text.lower()

    feature_keywords = [
        "user login",
        "login",
        "registration",
        "sign up",
        "dashboard",
        "admin management",
        "payment",
        "online payment",
        "shopping cart",
        "product catalogue",
        "product catalog",
        "search",
        "notifications",
        "mobile responsive",
        "reporting",
        "authentication"
    ]

    features = []

    for keyword in feature_keywords:
        if keyword in lower and keyword.title() not in features:
            features.append(keyword.title())

    dates = re.findall(
        r'\b(?:within|in|by|before)\s+\d+\s+'
        r'(?:days?|weeks?|months?|years?)\b',
        text,
        flags=re.IGNORECASE
    )

    budget_matches = re.findall(
        r'(?:₹|rs\.?|inr|\$)\s?[\d,]+(?:\.\d+)?',
        text,
        flags=re.IGNORECASE
    )

    constraints = []

    if "mobile responsive" in lower:
        constraints.append("Mobile responsive")

    if "secure" in lower or "security" in lower:
        constraints.append("Security requirements mentioned")

    requirements = []

    for feature in features:
        requirements.append({
            "category": "Feature",
            "description": feature,
            "status": "Confirmed",
            "evidence": feature
        })

    requirements.extend([
        {
            "category": "Budget",
            "description": "Project budget",
            "status": "Confirmed" if budget_matches else "Missing",
            "evidence": ", ".join(budget_matches)
        },
        {
            "category": "Timeline",
            "description": "Project completion timeline",
            "status": "Confirmed" if dates else "Missing",
            "evidence": ", ".join(dates)
        },
        {
            "category": "Responsibilities",
            "description": "Team and client responsibilities",
            "status": "Missing",
            "evidence": ""
        }
    ])

    missing = [
        item["description"]
        for item in requirements
        if item["status"] == "Missing"
    ]

    confirmed_count = sum(
        1 for item in requirements
        if item["status"] == "Confirmed"
    )

    score = round(
        confirmed_count / max(len(requirements), 1) * 100
    )

    if "website" in lower:
        project_type = "Website"
    elif "mobile app" in lower or "application" in lower:
        project_type = "Application"
    else:
        project_type = "Project"

    deliverables = []

    if "website" in lower:
        deliverables.append("Website")
    elif "mobile app" in lower or "application" in lower:
        deliverables.append("Application")

    questions = [
        {
            "question": "What is the project budget?",
            "priority": "High"
        },
        {
            "question": "Who is responsible for development and approval?",
            "priority": "Medium"
        }
    ]

    if not dates:
        questions.insert(0, {
            "question": "What is the expected completion date?",
            "priority": "High"
        })

    if not features:
        questions.append({
            "question": "What features are required?",
            "priority": "High"
        })

    vague_terms = []

    for word in [
        "modern",
        "fast",
        "quickly",
        "user-friendly",
        "easy",
        "advanced"
    ]:
        if word in lower:
            vague_terms.append({
                "term": word,
                "explanation": "This term needs a measurable definition."
            })

    return {
        "original_request": text,

        "requirements": requirements,

        "vague_terms": vague_terms,

        "completeness_score": score,

        "score_breakdown": [
            {
                "category": "Explicit requirements",
                "score": confirmed_count,
                "max_score": len(requirements),
                "reason": "Based on information explicitly found in the request."
            }
        ],

        "brief": {
            "project_name": project_type + " (name not specified)",
            "features": features,
            "deliverables": deliverables,
            "constraints": constraints,
            "dates": dates,
            "responsibilities": [],
            "unresolved_fields": missing
        },

        "checklist": [
            {
                "task": item["description"],
                "status": item["status"]
            }
            for item in requirements
        ],

        "client_questions": questions,

        "risks": [
            {
                "title": "Incomplete project information",
                "description": "Some important project details have not been provided.",
                "severity": "Medium",
                "related_requirements": missing,
                "suggested_action": "Clarify missing information with the client."
            }
        ] if missing else [],

        "scope": {
            "included": features,
            "excluded": [],
            "undecided": missing
        },

        "readiness": {
            "status": "Ready" if not missing else "Not Ready",
            "readiness_score": score,
            "blockers": missing,
            "recommendations": [
                "Confirm missing project details with the client."
            ] if missing else []
        }
    }


# =========================================================
# COMPLETE MISSING TOP-LEVEL FIELDS
# =========================================================

def complete_analysis(result, client_request):

    if not isinstance(result, dict):
        raise ValueError("AI returned an invalid JSON object.")

    fallback = fallback_analysis(client_request)

    for field in RESPONSE_SCHEMA["required"]:

        if field not in result or result[field] is None:

            logger.warning(
                "AI response missing '%s'. Using fallback value.",
                field
            )

            result[field] = fallback[field]

    return result


# =========================================================
# VALIDATE AI RESPONSE
# =========================================================

def validate_analysis(result):

    if not isinstance(result, dict):
        raise ValueError("AI returned an invalid response.")

    required_fields = RESPONSE_SCHEMA["required"]

    missing_fields = [
        field for field in required_fields
        if field not in result
    ]

    if missing_fields:
        raise ValueError(
            f"AI response is missing fields: {missing_fields}"
        )

    return result


# =========================================================
# MAIN ANALYSIS FUNCTION
# GEMINI PRIMARY -> GROQ FALLBACK -> RULE-BASED FALLBACK
# =========================================================

def analyze_request(client_request):

    if not client_request or not client_request.strip():
        raise ValueError("Client request cannot be empty.")

    # -----------------------------------------------------
    # 1. TRY GEMINI FIRST
    # -----------------------------------------------------

    try:

        logger.info("Trying Gemini API...")

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=client_request,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "response_mime_type": "application/json",
                "response_schema": RESPONSE_SCHEMA,
            }
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        result = json.loads(response.text)

        result = complete_analysis(
            result,
            client_request
        )

        validate_analysis(result)

        logger.info("Gemini analysis successful.")

        return result

    except Exception:

        logger.exception(
            "Gemini failed. Switching to Groq fallback."
        )

    # -----------------------------------------------------
    # 2. TRY GROQ
    # -----------------------------------------------------

    if groq_client is not None:

        try:

            logger.info("Trying Groq API...")

            groq_system_prompt = (
                SYSTEM_PROMPT
                + "\n\nReturn ONLY a valid JSON object."
                + "\nFollow the exact JSON schema provided."
                + "\nEvery required field must be included."
                + "\nUse empty arrays when there is no information."
                + "\nUse empty strings when a string value is unknown."
                + "\nDo not use null values."
                + "\nDo not include Markdown or text outside the JSON."
                + "\nDo not invent requirements, dates, budgets, or decisions."
                + "\nClearly mark missing information as Missing."
            )

            response = groq_client.chat.completions.create(
                model=GROQ_MODEL,

                messages=[
                    {
                        "role": "system",
                        "content": groq_system_prompt
                    },
                    {
                        "role": "user",
                        "content": client_request
                    }
                ],

                response_format={"type": "json_object"},
                temperature=0.2,
                max_completion_tokens=8192
            )

            choice = response.choices[0]

            logger.info(
                "Groq finish reason: %s",
                choice.finish_reason
            )

            response_text = choice.message.content

            if not response_text:
                raise ValueError("Groq returned an empty response.")

            result = json.loads(response_text)

            result = complete_analysis(
                result,
                client_request
            )

            validate_analysis(result)

            logger.info("Groq analysis successful.")

            return result

        except Exception:

            logger.exception(
                "Groq failed. Switching to rule-based fallback."
            )

    else:

        logger.warning(
            "GROQ_API_KEY is not configured. "
            "Using rule-based fallback."
        )

    # -----------------------------------------------------
    # 3. RULE-BASED FALLBACK
    # -----------------------------------------------------

    logger.warning(
        "Using rule-based fallback analysis."
    )

    result = fallback_analysis(client_request)

    validate_analysis(result)

    return result


# =========================================================
# CHANGE TRACKER SCHEMA
# =========================================================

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


# =========================================================
# REQUIREMENT CHANGE TRACKER
# =========================================================

def compare_requirements(version_1, version_2):

    if not version_1 or not version_2:
        raise ValueError(
            "Both version_1 and version_2 are required."
        )

    response = client.models.generate_content(
        model=GEMINI_MODEL,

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

    if not response.text:
        raise ValueError(
            "Gemini returned an empty change-tracker response."
        )

    return json.loads(response.text)
