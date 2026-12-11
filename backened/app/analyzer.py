import re

from app.models import (
    Requirement,
    VagueTerm,
    ChecklistItem,
    ClientQuestion,
    ProjectBrief,
    AnalysisResponse,
    ScoreBreakdown,
)


# 1. Vague words and clarification questions

VAGUE_WORDS = {
    "modern": "The expected design style is not specified.",
    "simple": "The meaning of simple is unclear.",
    "asap": "An exact deadline is not provided.",
    "quickly": "The expected completion time is unclear.",
    "user-friendly": "The expected usability requirements are unclear.",
    "attractive": "The expected visual appearance is not specified.",
    "responsive": "The required screen sizes and device support are not specified.",
    "secure": "The expected security measures are not specified.",
    "fast": "The expected performance or response speed is not specified.",
    "easy to use": "The expected ease-of-use requirements are unclear.",
}

VAGUE_QUESTIONS = {
    "modern": "What design style, visual appearance, or reference websites do you prefer?",
    "simple": "Which features should be included, and what should the user experience look like?",
    "asap": "What is the exact project deadline?",
    "quickly": "What is the exact project deadline?",
    "user-friendly": "What usability features or user experience do you expect?",
    "attractive": "What design style, visual appearance, or reference websites do you prefer?",
    "responsive": "Which devices and screen sizes should the application support?",
    "secure": "What security measures or authentication requirements are expected?",
    "fast": "What page-loading or response-time expectations do you have?",
    "easy to use": "What usability features or user experience do you expect?",
}


# 2. Helper functions

def contains_any(text: str, phrases: list[str]) -> bool:
    return any(
        re.search(
            r"(?<!\w)" + re.escape(phrase) + r"(?!\w)",
            text,
            re.IGNORECASE,
        )
        for phrase in phrases
    )


def add_requirement(
    requirements: list,
    category: str,
    description: str,
    status: str,
    evidence: str | None = None,
) -> None:
    exists = any(
        item.category == category
        and item.description == description
        for item in requirements
    )

    if not exists:
        requirements.append(
            Requirement(
                category=category,
                description=description,
                status=status,
                evidence=evidence,
            )
        )


def add_question(
    questions: list,
    question: str,
    priority: str = "Medium",
) -> None:
    normalized = re.sub(
        r"\s+", " ", question.strip().casefold()
    )

    exists = any(
        re.sub(r"\s+", " ", item.question.strip().casefold())
        == normalized
        for item in questions
    )

    if not exists:
        questions.append(
            ClientQuestion(
                question=question,
                priority=priority,
            )
        )


# 3. Project name extraction

def extract_project_name(text: str) -> str:

    project_patterns = [
        r"management system",
        r"booking system",
        r"attendance system",
        r"inventory system",
        r"tracking system",
        r"learning platform",
        r"e-commerce platform",
        r"shopping platform",
        r"job portal",
        r"service portal",
    ]

    endings = "|".join(project_patterns)

    pattern = (
        r"\b(?:build|create|develop|design|make)\s+"
        r"(?:a|an)?\s*"
        r"((?:[a-z][a-z'-]*\s+){0,4}"
        r"(?:" + endings + r"))\b"
    )

    match = re.search(pattern, text, re.IGNORECASE)

    if match:
        return match.group(1).strip().title()

    fallback_names = [
        ("shopping website", "Shopping Website"),
        ("e-commerce website", "E-Commerce Website"),
        ("ecommerce website", "E-Commerce Website"),
        ("mobile application", "Mobile Application"),
        ("mobile app", "Mobile Application"),
        ("web application", "Web Application"),
        ("web app", "Web Application"),
        ("website", "Website"),
    ]

    lower_text = text.lower()

    for phrase, name in fallback_names:
        if phrase in lower_text:
            return name

    return "To be confirmed"


# 4. Project-specific question generator

def generate_project_questions(
    lower_text: str,
    features: list,
    client_questions: list,
    payment_mentioned: bool,
    payment_not_required: bool,
) -> None:

    # Shopping website questions
    is_shopping_project = contains_any(
        lower_text,
        [
            "shopping website",
            "e-commerce website",
            "ecommerce website",
            "online shopping website",
            "shopping platform",
            "e-commerce platform",
        ],
    )

    if is_shopping_project:

        if not contains_any(
            lower_text,
            [
                "product catalogue",
                "product catalog",
                "product listing",
                "product listings",
                "product management",
                "products",
                "inventory",
            ],
        ):
            add_question(
                client_questions,
                "How should products be displayed and managed in the product catalogue?",
                "High",
            )

        if not contains_any(
            lower_text,
            ["shopping cart", "cart", "basket", "add to cart"],
        ):
            add_question(
                client_questions,
                "Should customers be able to add products to a shopping cart?",
                "High",
            )

        if not contains_any(
            lower_text,
            [
                "checkout",
                "order placement",
                "place orders",
                "place an order",
                "order processing",
            ],
        ):
            add_question(
                client_questions,
                "What checkout and order-placement process should customers follow?",
                "High",
            )

        if not payment_mentioned and not payment_not_required:
            add_question(
                client_questions,
                "Should customers be able to pay online? If yes, which payment methods are required?",
                "High",
            )

        if not contains_any(
            lower_text,
            [
                "order tracking",
                "track orders",
                "track order",
                "order status",
                "delivery tracking",
                "shipment tracking",
            ],
        ):
            add_question(
                client_questions,
                "Should customers be able to track their orders and delivery status?",
                "Medium",
            )

        if not contains_any(
            lower_text,
            [
                "search",
                "product filter",
                "filters",
                "filter products",
                "sorting",
                "sort products",
            ],
        ):
            add_question(
                client_questions,
                "Should customers be able to search, filter, and sort products?",
                "Medium",
            )

    # Booking system questions
    is_booking_project = contains_any(
        lower_text,
        [
            "booking system",
            "appointment booking",
            "reservation system",
            "booking website",
        ],
    )

    if is_booking_project:

        if not contains_any(
            lower_text,
            ["availability", "available slots", "time slots", "calendar"],
        ):
            add_question(
                client_questions,
                "How should users view available dates and time slots?",
                "High",
            )

        if not contains_any(
            lower_text,
            [
                "booking confirmation",
                "confirmation email",
                "confirmation message",
            ],
        ):
            add_question(
                client_questions,
                "How should users receive booking confirmations?",
                "Medium",
            )

        if not contains_any(
            lower_text,
            ["cancellation", "cancel booking", "reschedule"],
        ):
            add_question(
                client_questions,
                "Should users be able to cancel or reschedule bookings?",
                "Medium",
            )

    # Attendance system questions
    is_attendance_project = contains_any(
        lower_text,
        [
            "attendance system",
            "attendance tracking",
            "student attendance",
            "mark attendance",
        ],
    )

    if is_attendance_project:

        if not contains_any(
            lower_text,
            [
                "attendance report",
                "attendance reports",
                "report generation",
            ],
        ):
            add_question(
                client_questions,
                "Should the system generate daily, monthly, or overall attendance reports?",
                "High",
            )

        if not contains_any(
            lower_text,
            ["admin panel", "admin management", "administrator"],
        ):
            add_question(
                client_questions,
                "What permissions and responsibilities should administrators have?",
                "Medium",
            )


# 5. Questions about details missing from confirmed features

def generate_detail_questions(
    lower_text: str,
    features: list,
    client_questions: list,
) -> None:

    # Login details
    if "Login functionality" in features:

        if not contains_any(
            lower_text,
            [
                "email login",
                "login with email",
                "phone login",
                "login with phone",
                "mobile number login",
                "username and password",
                "social login",
                "google login",
                "otp login",
                "one-time password",
            ],
        ):
            add_question(
                client_questions,
                "Should users log in using email, phone number, username, or social login?",
                "High",
            )

    # Attendance tracking details
    if "Attendance tracking" in features:

        if not contains_any(
            lower_text,
            [
                "manually",
                "manual attendance",
                "automatically",
                "automatic attendance",
                "biometric",
                "face recognition",
                "qr code",
                "qr-based",
                "gps attendance",
            ],
        ):
            add_question(
                client_questions,
                "Should attendance be marked manually by an administrator or automatically using QR codes, biometrics, or another method?",
                "High",
            )

    # Attendance report details
    if "Attendance reports" in features:

        if not contains_any(
            lower_text,
            [
                "pdf",
                "excel",
                "csv",
                "downloadable report",
                "download reports",
                "export reports",
            ],
        ):
            add_question(
                client_questions,
                "Should attendance reports be downloadable as PDF, Excel, or both?",
                "Medium",
            )

    # Admin management details
    if "Admin management" in features:

        if not contains_any(
            lower_text,
            [
                "admin permissions",
                "administrator permissions",
                "admin roles",
                "role-based access",
                "access control",
                "admin can",
                "administrator can",
                "manage users",
                "manage students",
            ],
        ):
            add_question(
                client_questions,
                "What permissions should administrators have, such as managing users, editing records, and viewing reports?",
                "High",
            )

    # Mobile application platform details
    if "Mobile application" in features:

        if not contains_any(
            lower_text,
            [
                "android",
                "ios",
                "both platforms",
                "cross-platform",
                "cross platform",
            ],
        ):
            add_question(
                client_questions,
                "Should the mobile application support Android, iOS, or both?",
                "Medium",
            )


# 6. Main analysis function

def analyze_request(original_request: str):

    text = original_request.strip()
    lower_text = text.lower()

    requirements = []
    vague_terms = []
    checklist = []
    client_questions = []

    features = []
    deliverables = []
    constraints = []
    dates = []
    responsibilities = []
    unresolved_fields = []

    def add_unresolved(field: str) -> None:
        if field not in unresolved_fields:
            unresolved_fields.append(field)

    # 6.1 Project name
    project_name = extract_project_name(text)

    # 6.2 Vague word detection
    for word, explanation in VAGUE_WORDS.items():

        match = re.search(
            r"(?<!\w)" + re.escape(word) + r"(?!\w)",
            text,
            re.IGNORECASE,
        )

        if match:

            vague_terms.append(
                VagueTerm(
                    term=word,
                    explanation=explanation,
                )
            )

            add_requirement(
                requirements,
                "General",
                explanation,
                "Unclear",
                match.group(0),
            )

    # 6.3 Feature identification
    feature_patterns = {
        "Shopping website": [
            "shopping website",
            "e-commerce website",
            "ecommerce website",
            "online shopping website",
        ],
        "Login functionality": [
            "login",
            "log in",
            "sign in",
            "authentication",
            "user authentication",
        ],
        "Dashboard": ["dashboard"],
        "Search functionality": [
            "search",
            "search functionality",
        ],
        "Mobile application": [
            "mobile app",
            "mobile application",
        ],
        "Attendance tracking": [
            "student attendance tracking",
            "attendance tracking",
            "track attendance",
            "mark attendance",
        ],
        "Attendance reports": [
            "attendance reports",
            "attendance report",
        ],
        "Admin management": [
            "admin management",
            "admin panel",
            "admin dashboard",
            "administrator management",
        ],
        "Student management": [
            "student management",
            "manage students",
        ],
        "Notification system": [
            "notifications",
            "notification system",
            "send alerts",
        ],
        "Profile management": [
            "profile management",
            "user profile",
            "manage profile",
        ],
        "Timetable management": [
            "timetable management",
            "manage timetable",
            "class schedule",
        ],
        "Report generation": [
            "report generation",
            "generate reports",
            "generate report",
            "reports",
            "report",
        ],
    }

    for feature, keywords in feature_patterns.items():

        matched_keyword = next(
            (
                keyword
                for keyword in keywords
                if keyword in lower_text
            ),
            None,
        )

        if matched_keyword:

            if (
                feature == "Report generation"
                and contains_any(
                    lower_text,
                    ["attendance report", "attendance reports"],
                )
            ):
                continue

            if feature not in features:
                features.append(feature)

            add_requirement(
                requirements,
                "Features",
                f"{feature} is required.",
                "Confirmed",
                matched_keyword,
            )

    # General website detection
    if (
        contains_any(
            lower_text,
            ["website", "web application", "web app"],
        )
        and "Shopping website" not in features
        and "Website" not in features
    ):

        features.append("Website")

        add_requirement(
            requirements,
            "Features",
            "A website is required.",
            "Confirmed",
            "website",
        )

    # 6.4 Payment classification
    payment_not_required = re.search(
        r"\b(?:payment|payments|payment functionality)"
        r"\s+(?:is|are)\s+(?:not required|not needed|unnecessary)"
        r"|\bno payment\b"
        r"|\bwithout payment\b",
        lower_text,
    )

    payment_mentioned = contains_any(
        lower_text,
        [
            "payment",
            "payments",
            "checkout",
            "online transaction",
        ],
    )

    if payment_not_required:

        add_requirement(
            requirements,
            "Features",
            "Payment functionality is explicitly not required.",
            "Confirmed",
            payment_not_required.group(0),
        )

    elif payment_mentioned:

        add_requirement(
            requirements,
            "Features",
            "Payment functionality is mentioned, but its details are unclear.",
            "Unclear",
            "payment",
        )

        add_question(
            client_questions,
            "Which payment methods should the application support?",
            "High",
        )

        payment_method_unclear = re.search(
            r"\bpayment\s+methods?\b.{0,50}"
            r"\b(?:not\s+decided|not\s+specified|undecided|unclear|"
            r"not\s+confirmed|yet\s+to\s+decide|to\s+be\s+decided)\b"
            r"|"
            r"\b(?:not\s+decided|not\s+specified|undecided|unclear|"
            r"not\s+confirmed|yet\s+to\s+decide|to\s+be\s+decided)\b"
            r".{0,50}\bpayment\s+methods?\b",
            lower_text,
        )

        if payment_method_unclear:
            add_unresolved("Payment method")

    # 6.5 Deliverable identification
    if contains_any(
        lower_text,
        ["website", "web application", "web app"],
    ):

        deliverables.append("Completed website")

        add_requirement(
            requirements,
            "Deliverables",
            "A completed website is expected.",
            "Confirmed",
            "website",
        )

    elif contains_any(
        lower_text,
        ["mobile application", "mobile app"],
    ):

        deliverables.append("Completed mobile application")

        add_requirement(
            requirements,
            "Deliverables",
            "A completed mobile application is expected.",
            "Confirmed",
            "mobile application",
        )

    elif contains_any(
        lower_text,
        ["application", "app"],
    ):

        deliverables.append("Completed application")

        add_requirement(
            requirements,
            "Deliverables",
            "A completed application is expected.",
            "Confirmed",
            "application",
        )

    # 6.6 Budget detection
    budget_match = re.search(
        r"(?:₹|rs\.?|inr)\s?[\d,]+(?:\.\d+)?"
        r"|(?:\$|usd)\s?[\d,]+(?:\.\d+)?",
        text,
        re.IGNORECASE,
    )

    if budget_match:

        constraints.append(
            f"Budget: {budget_match.group(0)}"
        )

        add_requirement(
            requirements,
            "Budget",
            f"Project budget is specified as {budget_match.group(0)}.",
            "Confirmed",
            budget_match.group(0),
        )

    else:
        add_unresolved("Budget")

    # 6.7 Deadline detection
    deadline_match = re.search(
        r"\b(?:within|in|by|before)\s+\d+\s+"
        r"(?:days?|weeks?|months?)\b",
        lower_text,
    )

    if deadline_match:

        dates.append(deadline_match.group(0))

        add_requirement(
            requirements,
            "Deadline",
            f"Deadline is specified as {deadline_match.group(0)}.",
            "Confirmed",
            deadline_match.group(0),
        )

    elif contains_any(lower_text, ["quickly", "asap"]):

        dates.append("Deadline mentioned but unclear")
        add_unresolved("Deadline")

        add_requirement(
            requirements,
            "Deadline",
            "A deadline is mentioned, but an exact timeframe is not provided.",
            "Unclear",
            "quickly/asap",
        )

    else:
        add_unresolved("Deadline")

    # 6.8 Responsibility extraction
    responsibility_pattern = (
        r"\b(?:the\s+)?"
        r"(?:development\s+team|project\s+team|client|team|developer)"
        r"\s+will\s+.*?"
        r"(?=(?:\s+and\s+(?:the\s+)?"
        r"(?:development\s+team|project\s+team|client|team|developer)"
        r"\s+will\b)|[.!?;]|$)"
    )

    for match in re.finditer(
        responsibility_pattern,
        text,
        re.IGNORECASE,
    ):

        responsibility = match.group(0).strip()

        if responsibility and responsibility not in responsibilities:

            responsibilities.append(responsibility)

            add_requirement(
                requirements,
                "Responsibilities",
                f"{responsibility}.",
                "Confirmed",
                responsibility,
            )

    if not responsibilities:
        add_unresolved("Responsibilities")

    # 6.9 Add missing information to requirements
    for field in unresolved_fields:

        if field == "Payment method":

            add_requirement(
                requirements,
                field,
                "Payment method details are not specified.",
                "Unclear",
                None,
            )

        elif (
            field == "Deadline"
            and "Deadline mentioned but unclear" in dates
        ):
            continue

        else:

            add_requirement(
                requirements,
                field,
                f"{field} information is not provided.",
                "Missing",
                None,
            )

    # 6.10 Questions for vague terms
    for item in vague_terms:

        question = VAGUE_QUESTIONS.get(item.term)

        if question:

            priority = (
                "High"
                if item.term in ["asap", "quickly", "secure"]
                else "Medium"
            )

            add_question(
                client_questions,
                question,
                priority,
            )

    # 6.11 Questions for missing information
    for field in unresolved_fields:

        if (
            field == "Deadline"
            and contains_any(lower_text, ["quickly", "asap"])
        ):
            continue

        if field == "Payment method":
            continue

        question = (
            f"Could you clarify the project {field.lower()}?"
        )

        priority = (
            "High"
            if field in ["Deadline", "Budget"]
            else "Medium"
        )

        add_question(
            client_questions,
            question,
            priority,
        )

    # 6.12 Remember question count before project-specific checks
    detail_question_start = len(client_questions)

    # 6.13 Project-specific clarification questions
    generate_project_questions(
        lower_text=lower_text,
        features=features,
        client_questions=client_questions,
        payment_mentioned=payment_mentioned,
        payment_not_required=bool(payment_not_required),
    )

    # 6.14 Questions about details of confirmed features
    generate_detail_questions(
        lower_text=lower_text,
        features=features,
        client_questions=client_questions,
    )

    # Capture project-specific and feature-detail questions
    detail_questions = client_questions[detail_question_start:]

    # Add unanswered implementation details to project brief
    for question in detail_questions:
        add_unresolved(question.question)

    # 6.15 Checklist generation
    for feature in features:

        checklist.append(
            ChecklistItem(
                task=f"Develop {feature}",
                status="To do",
            )
        )

    for deliverable in deliverables:

        checklist.append(
            ChecklistItem(
                task=f"Complete deliverable: {deliverable}",
                status="To do",
            )
        )

    if payment_mentioned and not payment_not_required:

        checklist.append(
            ChecklistItem(
                task="Confirm and implement the required payment methods",
                status="To do",
            )
        )

    # 6.16 Completeness score
    score_breakdown = []

    # Features: 15 points
    feature_score = 15 if features else 0

    score_breakdown.append(
        ScoreBreakdown(
            category="Features",
            score=feature_score,
            max_score=15,
            reason=(
                "Project features have been identified."
                if features
                else "No project features have been identified."
            ),
        )
    )

    # Deliverables: 10 points
    deliverable_score = 10 if deliverables else 0

    score_breakdown.append(
        ScoreBreakdown(
            category="Deliverables",
            score=deliverable_score,
            max_score=10,
            reason=(
                "Expected deliverables have been identified."
                if deliverables
                else "Expected deliverables are not specified."
            ),
        )
    )

    # Budget: 10 points
    budget_score = 10 if budget_match else 0

    score_breakdown.append(
        ScoreBreakdown(
            category="Budget",
            score=budget_score,
            max_score=10,
            reason=(
                "Project budget is specified."
                if budget_match
                else "Project budget is missing."
            ),
        )
    )

    # Deadline: 10 points
    if deadline_match:
        deadline_score = 10
        deadline_reason = "An exact project timeframe is specified."

    elif contains_any(lower_text, ["quickly", "asap"]):
        deadline_score = 5
        deadline_reason = "A deadline is mentioned, but it is vague."

    else:
        deadline_score = 0
        deadline_reason = "No project deadline is specified."

    score_breakdown.append(
        ScoreBreakdown(
            category="Deadline",
            score=deadline_score,
            max_score=10,
            reason=deadline_reason,
        )
    )

    # Responsibilities: 10 points
    responsibility_score = 10 if responsibilities else 0

    score_breakdown.append(
        ScoreBreakdown(
            category="Responsibilities",
            score=responsibility_score,
            max_score=10,
            reason=(
                "Client or development team responsibilities are specified."
                if responsibilities
                else "Responsibilities are not specified."
            ),
        )
    )

    # Clarity: 5 points
    clarity_score = max(
        0,
        5 - min(len(vague_terms), 5),
    )

    score_breakdown.append(
        ScoreBreakdown(
            category="Clarity",
            score=clarity_score,
            max_score=5,
            reason=(
                f"{len(vague_terms)} vague terms detected."
                if vague_terms
                else "No known vague terms were detected."
            ),
        )
    )

    # Project-specific implementation details: 20 points
    expected_detail_count = 0

    is_shopping_project = contains_any(
        lower_text,
        [
            "shopping website",
            "e-commerce website",
            "ecommerce website",
            "online shopping website",
            "shopping platform",
            "e-commerce platform",
        ],
    )

    is_booking_project = contains_any(
        lower_text,
        [
            "booking system",
            "appointment booking",
            "reservation system",
            "booking website",
        ],
    )

    is_attendance_project = contains_any(
        lower_text,
        [
            "attendance system",
            "attendance tracking",
            "student attendance",
            "mark attendance",
        ],
    )

    if is_shopping_project:
        expected_detail_count += 6

    if is_booking_project:
        expected_detail_count += 3

    if is_attendance_project:
        expected_detail_count += 5

    if expected_detail_count > 0:

        unanswered_count = min(
            len(detail_questions),
            expected_detail_count,
        )

        detail_score = round(
            20 * (
                expected_detail_count - unanswered_count
            ) / expected_detail_count,
            2,
        )

        score_breakdown.append(
            ScoreBreakdown(
                category="Implementation Details",
                score=detail_score,
                max_score=20,
                reason=(
                    f"{unanswered_count} of {expected_detail_count} "
                    "project-specific details still need clarification."
                ),
            )
        )

    # Calculate final percentage
    total_score = sum(
        item.score for item in score_breakdown
    )

    maximum_score = sum(
        item.max_score for item in score_breakdown
    )

    completeness_score = round(
        (total_score / maximum_score) * 100,
        2,
    ) if maximum_score else 0

    # 6.17 Structured project brief
    brief = ProjectBrief(
        project_name=project_name,
        features=features or ["To be confirmed"],
        deliverables=deliverables or ["To be confirmed"],
        constraints=constraints or ["To be confirmed"],
        dates=dates or ["To be confirmed"],
        responsibilities=responsibilities or ["To be confirmed"],
        unresolved_fields=unresolved_fields,
    )

    # 6.18 API response
    return AnalysisResponse(
        original_request=text,
        requirements=requirements,
        vague_terms=vague_terms,
        completeness_score=completeness_score,
        score_breakdown=score_breakdown,
        brief=brief,
        checklist=checklist,
        client_questions=client_questions,
    )