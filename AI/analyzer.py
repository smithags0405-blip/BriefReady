import os
import json
import re
import logging
from typing import List, Literal

from dotenv import load_dotenv
from google import genai
from groq import Groq
from pydantic import BaseModel, ValidationError

from AI.prompts import SYSTEM_PROMPT, CHANGE_TRACKER_PROMPT


# =========================================================
# ENVIRONMENT VARIABLES AND API CLIENTS
# =========================================================

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

client = (
    genai.Client(api_key=gemini_api_key)
    if gemini_api_key
    else None
)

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

        "original_request": {
            "type": "STRING"
        },

        "requirements": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {

                    "category": {
                        "type": "STRING"
                    },

                    "description": {
                        "type": "STRING"
                    },

                    "status": {
                        "type": "STRING",
                        "enum": [
                            "Confirmed",
                            "Unclear",
                            "Missing"
                        ]
                    },

                    "evidence": {
                        "type": "STRING"
                    }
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

                    "term": {
                        "type": "STRING"
                    },

                    "explanation": {
                        "type": "STRING"
                    }
                },

                "required": [
                    "term",
                    "explanation"
                ]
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

                    "category": {
                        "type": "STRING"
                    },

                    "score": {
                        "type": "NUMBER"
                    },

                    "max_score": {
                        "type": "NUMBER"
                    },

                    "reason": {
                        "type": "STRING"
                    }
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

                "project_name": {
                    "type": "STRING"
                },

                "features": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },

                "deliverables": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },

                "constraints": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },

                "dates": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },

                "responsibilities": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },

                "unresolved_fields": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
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

                    "task": {
                        "type": "STRING"
                    },

                    "status": {
                        "type": "STRING"
                    }
                },

                "required": [
                    "task",
                    "status"
                ]
            }
        },

        "client_questions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {

                    "question": {
                        "type": "STRING"
                    },

                    "priority": {
                        "type": "STRING",
                        "enum": [
                            "High",
                            "Medium",
                            "Low"
                        ]
                    }
                },

                "required": [
                    "question",
                    "priority"
                ]
            }
        },

        "risks": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {

                    "title": {
                        "type": "STRING"
                    },

                    "description": {
                        "type": "STRING"
                    },

                    "severity": {
                        "type": "STRING",
                        "enum": [
                            "High",
                            "Medium",
                            "Low"
                        ]
                    },

                    "related_requirements": {
                        "type": "ARRAY",
                        "items": {
                            "type": "STRING"
                        }
                    },

                    "suggested_action": {
                        "type": "STRING"
                    }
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
                    "items": {
                        "type": "STRING"
                    }
                },

                "excluded": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },

                "undecided": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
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
                    "enum": [
                        "Ready",
                        "Almost Ready",
                        "Not Ready"
                    ]
                },

                "readiness_score": {
                    "type": "NUMBER"
                },

                "blockers": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
                },

                "recommendations": {
                    "type": "ARRAY",
                    "items": {
                        "type": "STRING"
                    }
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
# PYDANTIC MODELS
# =========================================================

class RequirementModel(BaseModel):
    category: str
    description: str
    status: Literal[
        "Confirmed",
        "Unclear",
        "Missing"
    ]
    evidence: str


class VagueTermModel(BaseModel):
    term: str
    explanation: str


class ScoreBreakdownModel(BaseModel):
    category: str
    score: float
    max_score: float
    reason: str


class BriefModel(BaseModel):
    project_name: str
    features: List[str]
    deliverables: List[str]
    constraints: List[str]
    dates: List[str]
    responsibilities: List[str]
    unresolved_fields: List[str]


class ChecklistModel(BaseModel):
    task: str
    status: str


class ClientQuestionModel(BaseModel):
    question: str
    priority: Literal[
        "High",
        "Medium",
        "Low"
    ]


class RiskModel(BaseModel):
    title: str
    description: str
    severity: Literal[
        "High",
        "Medium",
        "Low"
    ]
    related_requirements: List[str]
    suggested_action: str


class ScopeModel(BaseModel):
    included: List[str]
    excluded: List[str]
    undecided: List[str]


class ReadinessModel(BaseModel):
    status: Literal[
        "Ready",
        "Almost Ready",
        "Not Ready"
    ]
    readiness_score: float
    blockers: List[str]
    recommendations: List[str]


class AnalysisModel(BaseModel):
    original_request: str
    requirements: List[RequirementModel]
    vague_terms: List[VagueTermModel]
    completeness_score: float
    score_breakdown: List[ScoreBreakdownModel]
    brief: BriefModel
    checklist: List[ChecklistModel]
    client_questions: List[ClientQuestionModel]
    risks: List[RiskModel]
    scope: ScopeModel
    readiness: ReadinessModel


# =========================================================
# CONVERT GEMINI SCHEMA TO GROQ JSON SCHEMA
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

        properties = converted.get(
            "properties",
            {}
        )

        converted["required"] = list(
            properties.keys()
        )

        converted["additionalProperties"] = False

    return converted


GROQ_RESPONSE_SCHEMA = convert_to_groq_schema(
    RESPONSE_SCHEMA
)


# =========================================================
# RULE-BASED FALLBACK ANALYSIS
# =========================================================

def fallback_analysis(client_request):

    text = client_request.strip()
    lower = text.lower()

    # -----------------------------------------------------
    # Helper functions
    # -----------------------------------------------------

    def contains_any(words):

        return any(
            word in lower
            for word in words
        )

    def evidence_for(words):

        found = []

        for word in words:

            if word in lower:
                found.append(word)

        return ", ".join(found)

    # -----------------------------------------------------
    # VAGUE TERMS
    # -----------------------------------------------------

    vague_terms = []

    vague_words = {

        "modern":
            "The term 'modern' is subjective and needs measurable design or technology expectations.",

        "fast":
            "The term 'fast' needs a measurable performance target such as response time.",

        "quickly":
            "The term 'quickly' does not provide a specific deadline.",

        "user-friendly":
            "The term 'user-friendly' is subjective and needs measurable usability expectations.",

        "easy":
            "The term 'easy' is subjective and needs clearer usability expectations.",

        "advanced":
            "The term 'advanced' is unclear without specifying the required functionality.",

        "simple":
            "The term 'simple' is subjective and needs clearer scope or functionality details.",

        "secure":
            "The term 'secure' needs specific security requirements or standards.",

        "scalable":
            "The term 'scalable' needs measurable expectations such as users, traffic, or load."
    }

    for word, explanation in vague_words.items():

        if word in lower:

            vague_terms.append({

                "term": word,

                "explanation": explanation
            })

    # -----------------------------------------------------
    # FEATURES
    # -----------------------------------------------------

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

        if keyword in lower:

            display_name = keyword.title()

            if display_name not in features:

                features.append(
                    display_name
                )

    # -----------------------------------------------------
    # TIMELINE
    # -----------------------------------------------------

    dates = re.findall(

        r'\b(?:within|in|by|before)\s+\d+\s+'
        r'(?:days?|weeks?|months?|years?)\b',

        text,

        flags=re.IGNORECASE
    )

    explicit_date_patterns = re.findall(

        r'\b(?:January|February|March|April|May|June|July|'
        r'August|September|October|November|December)'
        r'\s+\d{1,2}(?:,\s*\d{4})?\b',

        text,

        flags=re.IGNORECASE
    )

    dates.extend(
        explicit_date_patterns
    )

    dates = list(
        dict.fromkeys(dates)
    )

    # -----------------------------------------------------
    # BUDGET
    # -----------------------------------------------------

    budget_matches = re.findall(

        r'(?:₹|rs\.?|inr|\$)\s?[\d,]+(?:\.\d+)?',

        text,

        flags=re.IGNORECASE
    )

    # -----------------------------------------------------
    # RESPONSIBILITIES
    # -----------------------------------------------------

    responsibility_words = [

        "client will",
        "developer will",
        "team will",
        "designer will",
        "client is responsible",
        "developer is responsible",
        "team is responsible"
    ]

    responsibility_evidence = evidence_for(
        responsibility_words
    )

    # -----------------------------------------------------
    # TECHNICAL REQUIREMENTS
    # -----------------------------------------------------

    technical_words = [

        "python",
        "java",
        "javascript",
        "typescript",
        "react",
        "angular",
        "vue",
        "node",
        "node.js",
        "fastapi",
        "django",
        "flask",
        "mysql",
        "postgresql",
        "mongodb",
        "sql",
        "android",
        "ios",
        "windows",
        "linux",
        "aws",
        "azure",
        "firebase",
        "github"
    ]

    technical_evidence = evidence_for(
        technical_words
    )

    # -----------------------------------------------------
    # CONSTRAINTS
    # -----------------------------------------------------

    constraint_words = [

        "maximum",
        "minimum",
        "limit",
        "constraint",
        "mobile responsive",
        "mobile only",
        "desktop only",
        "android only",
        "ios only",
        "security requirement"
    ]

    constraint_evidence = evidence_for(
        constraint_words
    )

    # -----------------------------------------------------
    # ACCEPTANCE CRITERIA
    # -----------------------------------------------------

    acceptance_words = [

        "acceptance criteria",
        "accepted if",
        "must support",
        "must allow",
        "success when",
        "successful when",
        "should pass",
        "criteria"
    ]

    acceptance_evidence = evidence_for(
        acceptance_words
    )

    # -----------------------------------------------------
    # PROJECT OBJECTIVE
    # -----------------------------------------------------

    objective_words = [

        "build",
        "create",
        "develop",
        "design",
        "make",
        "need a",
        "need an",
        "want a",
        "want an",
        "website",
        "application",
        "app",
        "system",
        "platform"
    ]

    objective_evidence = evidence_for(
        objective_words
    )

    # -----------------------------------------------------
    # TARGET USERS
    # -----------------------------------------------------

    target_user_patterns = [

        "for customers",
        "for users",
        "for students",
        "for employees",
        "for clients",
        "for administrators",
        "for patients",
        "for teachers",
        "for college students",
        "used by customers",
        "used by users",
        "used by students",
        "used by employees"
    ]

    target_user_evidence = evidence_for(
        target_user_patterns
    )

    # -----------------------------------------------------
    # DELIVERABLE
    # -----------------------------------------------------

    deliverable_evidence = ""

    if "website" in lower:

        deliverable_evidence = "website"

    elif "mobile app" in lower:

        deliverable_evidence = "mobile app"

    elif "application" in lower:

        deliverable_evidence = "application"

    elif "platform" in lower:

        deliverable_evidence = "platform"

    elif "system" in lower:

        deliverable_evidence = "system"

    # -----------------------------------------------------
    # REQUIREMENT HELPER
    # -----------------------------------------------------

    def make_requirement(
        category,
        description,
        status,
        evidence
    ):

        return {

            "category": category,

            "description": description,

            "status": status,

            "evidence": evidence
        }

    # -----------------------------------------------------
    # EXACTLY 10 REQUIREMENT CATEGORIES
    # -----------------------------------------------------

    requirements = []

    # 1. Project Objective

    if objective_evidence:

        requirements.append(
            make_requirement(

                "Project Objective",

                "The client has requested a project to be created or developed.",

                "Confirmed",

                objective_evidence
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Project Objective",

                "Project objective has not been provided.",

                "Missing",

                ""
            )
        )

    # 2. Features / Functionality

    if features:

        requirements.append(
            make_requirement(

                "Features / Functionality",

                "The client explicitly mentioned: "
                + ", ".join(features),

                "Confirmed",

                ", ".join(features)
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Features / Functionality",

                "Required features have not been provided.",

                "Missing",

                ""
            )
        )

    # 3. Deliverables

    if deliverable_evidence:

        requirements.append(
            make_requirement(

                "Deliverables",

                "The requested deliverable is a "
                + deliverable_evidence
                + ".",

                "Confirmed",

                deliverable_evidence
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Deliverables",

                "Specific deliverables have not been provided.",

                "Missing",

                ""
            )
        )

    # 4. Target Users

    if target_user_evidence:

        requirements.append(
            make_requirement(

                "Target Users",

                "The client explicitly identified the target users.",

                "Confirmed",

                target_user_evidence
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Target Users",

                "Target users have not been explicitly provided.",

                "Missing",

                ""
            )
        )

    # 5. Timeline / Deadline

    if dates:

        requirements.append(
            make_requirement(

                "Timeline / Deadline",

                "The client provided a project timeline.",

                "Confirmed",

                ", ".join(dates)
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Timeline / Deadline",

                "No specific timeline or deadline was provided.",

                "Missing",

                ""
            )
        )

    # 6. Budget / Payment

    if budget_matches:

        requirements.append(
            make_requirement(

                "Budget / Payment",

                "The client provided budget information.",

                "Confirmed",

                ", ".join(budget_matches)
            )
        )

    elif contains_any([

        "budget",
        "payment",
        "pay",
        "cost",
        "price"

    ]):

        requirements.append(
            make_requirement(

                "Budget / Payment",

                "Budget or payment was mentioned but no specific amount was provided.",

                "Unclear",

                evidence_for([

                    "budget",
                    "payment",
                    "pay",
                    "cost",
                    "price"

                ])
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Budget / Payment",

                "Budget or payment information has not been provided.",

                "Missing",

                ""
            )
        )

    # 7. Responsibilities

    if responsibility_evidence:

        requirements.append(
            make_requirement(

                "Responsibilities",

                "The client explicitly mentioned responsibilities.",

                "Confirmed",

                responsibility_evidence
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Responsibilities",

                "Responsibilities have not been explicitly provided.",

                "Missing",

                ""
            )
        )

    # 8. Technical Requirements

    if technical_evidence:

        requirements.append(
            make_requirement(

                "Technical Requirements",

                "The client explicitly mentioned technical requirements.",

                "Confirmed",

                technical_evidence
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Technical Requirements",

                "Technical requirements have not been provided.",

                "Missing",

                ""
            )
        )

    # 9. Constraints

    if constraint_evidence:

        requirements.append(
            make_requirement(

                "Constraints",

                "The client mentioned project constraints.",

                "Confirmed",

                constraint_evidence
            )
        )

    elif vague_terms:

        requirements.append(
            make_requirement(

                "Constraints",

                "Some project expectations are subjective and need clarification.",

                "Unclear",

                ", ".join(
                    item["term"]
                    for item in vague_terms
                )
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Constraints",

                "Project constraints have not been provided.",

                "Missing",

                ""
            )
        )

    # 10. Acceptance Criteria

    if acceptance_evidence:

        requirements.append(
            make_requirement(

                "Acceptance Criteria",

                "The client explicitly mentioned acceptance or success criteria.",

                "Confirmed",

                acceptance_evidence
            )
        )

    else:

        requirements.append(
            make_requirement(

                "Acceptance Criteria",

                "Acceptance criteria have not been provided.",

                "Missing",

                ""
            )
        )

    # -----------------------------------------------------
    # SCORE BREAKDOWN
    # -----------------------------------------------------

    score_map = {

        "Confirmed": 10,

        "Unclear": 5,

        "Missing": 0
    }

    score_breakdown = []

    for requirement in requirements:

        score = score_map[
            requirement["status"]
        ]

        if requirement["status"] == "Confirmed":

            reason = (
                "Confirmed because the information "
                "was explicitly found in the client request."
            )

        elif requirement["status"] == "Unclear":

            reason = (
                "The topic was mentioned, but "
                "additional clarification is required."
            )

        else:

            reason = (
                "The client did not provide "
                "this information."
            )

        score_breakdown.append({

            "category":
                requirement["category"],

            "score":
                score,

            "max_score":
                10,

            "reason":
                reason
        })

    completeness_score = sum(

        item["score"]
        for item in score_breakdown
    )

    # -----------------------------------------------------
    # UNRESOLVED FIELDS
    # -----------------------------------------------------

    unresolved_fields = [

        item["category"]

        for item in requirements

        if item["status"] != "Confirmed"
    ]

    # -----------------------------------------------------
    # PROJECT NAME
    # -----------------------------------------------------

    if "website" in lower:

        project_name = "Website"

    elif "mobile app" in lower:

        project_name = "Mobile Application"

    elif "application" in lower:

        project_name = "Application"

    elif "platform" in lower:

        project_name = "Platform"

    elif "system" in lower:

        project_name = "System"

    else:

        project_name = "Project"

    project_name += " (name not specified)"

    # -----------------------------------------------------
    # CLIENT QUESTIONS
    # -----------------------------------------------------

    client_questions = []

    question_map = {

        "Target Users":
            "Who will use the project, and what are the main user groups?",

        "Timeline / Deadline":
            "What is the required completion date or project timeline?",

        "Budget / Payment":
            "What is the project budget or agreed payment arrangement?",

        "Responsibilities":
            "Who is responsible for development, content, testing, and approval?",

        "Technical Requirements":
            "Which technologies, platforms, hosting environment, or technical standards are required?",

        "Constraints":
            "Are there any specific limitations or constraints the project must follow?",

        "Acceptance Criteria":
            "What conditions must be satisfied for the project to be considered complete and accepted?",

        "Features / Functionality":
            "What specific features or functionality are required?"
    }

    for requirement in requirements:

        category = requirement["category"]

        if (
            requirement["status"] != "Confirmed"
            and category in question_map
        ):

            priority = "High"

            if category in [
                "Responsibilities",
                "Constraints"
            ]:

                priority = "Medium"

            client_questions.append({

                "question":
                    question_map[category],

                "priority":
                    priority
            })

    # Questions for vague terms

    for item in vague_terms:

        client_questions.append({

            "question": (
                "What does '"
                + item["term"]
                + "' mean specifically for this project?"
            ),

            "priority": "Medium"
        })

    # -----------------------------------------------------
    # RISKS
    # -----------------------------------------------------

    risks = []

    for requirement in requirements:

        if requirement["status"] == "Missing":

            risks.append({

                "title":
                    "Missing "
                    + requirement["category"]
                    + " information",

                "description": (
                    "The client did not provide "
                    + requirement["category"].lower()
                    + " information, which may affect "
                    "planning or scope decisions."
                ),

                "severity": (

                    "High"

                    if requirement["category"] in [
                        "Timeline / Deadline",
                        "Acceptance Criteria"
                    ]

                    else "Medium"
                ),

                "related_requirements": [
                    requirement["category"]
                ],

                "suggested_action": (
                    "Clarify this information with "
                    "the client before finalizing "
                    "the project scope."
                )
            })

        elif requirement["status"] == "Unclear":

            risks.append({

                "title":
                    "Unclear "
                    + requirement["category"],

                "description": (
                    "The client mentioned this area, "
                    "but the available information "
                    "needs clarification."
                ),

                "severity":
                    "Medium",

                "related_requirements": [
                    requirement["category"]
                ],

                "suggested_action": (
                    "Ask the client for a specific "
                    "clarification."
                )
            })

    # -----------------------------------------------------
    # SCOPE
    # -----------------------------------------------------

    scope_included = []

    for feature in features:

        scope_included.append(
            feature
        )

    if deliverable_evidence:

        scope_included.append(
            deliverable_evidence.title()
        )

    scope_undecided = list(
        unresolved_fields
    )

    # -----------------------------------------------------
    # READINESS
    # -----------------------------------------------------

    critical_categories = [

        "Project Objective",
        "Features / Functionality",
        "Deliverables",
        "Timeline / Deadline",
        "Acceptance Criteria"
    ]

    critical_missing = [

        item["category"]

        for item in requirements

        if (
            item["category"]
            in critical_categories

            and item["status"]
            != "Confirmed"
        )
    ]

    if (
        completeness_score == 100
        and not vague_terms
    ):

        readiness_status = "Ready"

        blockers = []

        recommendations = []

    elif (
        completeness_score >= 70
        and not critical_missing
    ):

        readiness_status = "Almost Ready"

        blockers = [

            item["category"]

            for item in requirements

            if item["status"] != "Confirmed"
        ]

        recommendations = [

            "Clarify the remaining project details "
            "before final approval."
        ]

    else:

        readiness_status = "Not Ready"

        blockers = critical_missing

        if not blockers:

            blockers = unresolved_fields

        recommendations = [

            "Clarify the missing or unclear project "
            "information before proceeding."
        ]

    # -----------------------------------------------------
    # BRIEF
    # -----------------------------------------------------

    brief = {

        "project_name":
            project_name,

        "features":
            features,

        "deliverables": (

            [deliverable_evidence]

            if deliverable_evidence

            else []
        ),

        "constraints": (

            [constraint_evidence]

            if constraint_evidence

            else []
        ),

        "dates":
            dates,

        "responsibilities": (

            [responsibility_evidence]

            if responsibility_evidence

            else []
        ),

        "unresolved_fields":
            unresolved_fields
    }

    # -----------------------------------------------------
    # CHECKLIST
    # -----------------------------------------------------

    checklist = []

    for requirement in requirements:

        checklist.append({

            "task": (
                "Confirm "
                + requirement["category"]
            ),

            "status":
                requirement["status"]
        })

    # -----------------------------------------------------
    # FINAL FALLBACK RESULT
    # -----------------------------------------------------

    return {

        "original_request":
            text,

        "requirements":
            requirements,

        "vague_terms":
            vague_terms,

        "completeness_score":
            completeness_score,

        "score_breakdown":
            score_breakdown,

        "brief":
            brief,

        "checklist":
            checklist,

        "client_questions":
            client_questions,

        "risks":
            risks,

        "scope": {

            "included":
                scope_included,

            "excluded":
                [],

            "undecided":
                scope_undecided
        },

        "readiness": {

            "status":
                readiness_status,

            "readiness_score":
                completeness_score,

            "blockers":
                blockers,

            "recommendations":
                recommendations
        }
    }


# =========================================================
# COMPLETE MISSING TOP-LEVEL FIELDS
# =========================================================

def complete_analysis(result, client_request):

    if not isinstance(result, dict):

        raise ValueError(
            "AI returned an invalid JSON object."
        )

    fallback = fallback_analysis(
        client_request
    )

    for field in RESPONSE_SCHEMA["required"]:

        if (
            field not in result
            or result[field] is None
        ):

            logger.warning(

                "AI response missing '%s'. "
                "Using fallback value.",

                field
            )

            result[field] = fallback[field]

    return result


# =========================================================
# PYDANTIC VALIDATION
# =========================================================

def validate_analysis(result):

    if not isinstance(result, dict):

        raise ValueError(
            "AI returned an invalid response."
        )

    try:

        validated = AnalysisModel.model_validate(
            result
        )

        return validated.model_dump()

    except ValidationError as e:

        raise ValueError(

            "AI response failed Pydantic validation: "
            + str(e)
        )


# =========================================================
# MAIN ANALYSIS FUNCTION
# GEMINI → GROQ → RULE-BASED FALLBACK
# =========================================================

def analyze_request(client_request):

    if (
        not client_request
        or not client_request.strip()
    ):

        raise ValueError(
            "Client request cannot be empty."
        )

    # -----------------------------------------------------
    # 1. GEMINI
    # -----------------------------------------------------

    if client is not None:

        try:

            logger.info(
                "Trying Gemini API..."
            )

            response = client.models.generate_content(

                model=GEMINI_MODEL,

                contents=client_request,

                config={

                    "system_instruction":
                        SYSTEM_PROMPT,

                    "response_mime_type":
                        "application/json",

                    "response_schema":
                        RESPONSE_SCHEMA
                }
            )

            if not response.text:

                raise ValueError(
                    "Gemini returned an empty response."
                )

            result = json.loads(
                response.text
            )

            result = complete_analysis(
                result,
                client_request
            )

            result = validate_analysis(
                result
            )

            logger.info(
                "Gemini analysis successful."
            )

            return result

        except Exception as e:

            logger.warning(

                "Gemini failed: %s. "
                "Switching to Groq fallback.",

                str(e)
            )

    else:

        logger.warning(

            "GEMINI_API_KEY is not configured. "
            "Skipping Gemini."
        )

    # -----------------------------------------------------
    # 2. GROQ
    # -----------------------------------------------------

    if groq_client is not None:

        try:

            logger.info(
                "Trying Groq API..."
            )

            groq_system_prompt = (

                SYSTEM_PROMPT

                + "\n\nReturn ONLY a valid JSON object."

                + "\nFollow the exact JSON schema provided."

                + "\nEvery required field must be included."

                + "\nUse empty arrays when there is no information."

                + "\nUse empty strings when a string value is unknown."

                + "\nDo not use null values."

                + "\nDo not include Markdown or text outside the JSON."

                + "\nDo not invent requirements, dates, "
                  "budgets, or decisions."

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

                response_format={
                    "type": "json_object"
                },

                temperature=0.2,

                max_completion_tokens=8192
            )

            choice = response.choices[0]

            logger.info(

                "Groq finish reason: %s",

                choice.finish_reason
            )

            response_text = (
                choice.message.content
            )

            if not response_text:

                raise ValueError(
                    "Groq returned an empty response."
                )

            result = json.loads(
                response_text
            )

            result = complete_analysis(
                result,
                client_request
            )

            result = validate_analysis(
                result
            )

            logger.info(
                "Groq analysis successful."
            )

            return result

        except Exception as e:

            logger.warning(

                "Groq failed: %s. "
                "Switching to rule-based fallback.",

                str(e)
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

    result = fallback_analysis(
        client_request
    )

    result = validate_analysis(
        result
    )

    return result


# =========================================================
# CHANGE TRACKER SCHEMA
# =========================================================

CHANGE_TRACKER_SCHEMA = {

    "type": "OBJECT",

    "properties": {

        "added": {

            "type": "ARRAY",

            "items": {
                "type": "STRING"
            }
        },

        "removed": {

            "type": "ARRAY",

            "items": {
                "type": "STRING"
            }
        },

        "modified": {

            "type": "ARRAY",

            "items": {

                "type": "OBJECT",

                "properties": {

                    "requirement": {
                        "type": "STRING"
                    },

                    "old_value": {
                        "type": "STRING"
                    },

                    "new_value": {
                        "type": "STRING"
                    },

                    "change_description": {
                        "type": "STRING"
                    }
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

            "items": {
                "type": "STRING"
            }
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

def compare_requirements(
    version_1,
    version_2
):

    if not version_1 or not version_2:

        raise ValueError(
            "Both version_1 and version_2 are required."
        )

    if client is None:

        raise ValueError(

            "GEMINI_API_KEY is required "
            "for requirement change tracking."
        )

    response = client.models.generate_content(

        model=GEMINI_MODEL,

        contents=json.dumps({

            "version_1": {

                "requirements":
                    version_1
            },

            "version_2": {

                "requirements":
                    version_2
            }
        }),

        config={

            "system_instruction":
                CHANGE_TRACKER_PROMPT,

            "response_mime_type":
                "application/json",

            "response_schema":
                CHANGE_TRACKER_SCHEMA
        }
    )

    if not response.text:

        raise ValueError(

            "Gemini returned an empty "
            "change-tracker response."
        )

    return json.loads(
        response.text
    )