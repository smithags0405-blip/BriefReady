from prompts import SYSTEM_PROMPT


def analyze_request(client_request):
    """
    Analyze a client request.

    The actual AI model will be connected later.
    For now, this function returns the structure
    that BriefReady expects.
    """

    if not client_request or not client_request.strip():
        raise ValueError("Client request cannot be empty.")

    result = {
        "confirmed": [],
        "unclear": [],
        "missing": [],
        "vague_words": [],
        "questions": [],
        "deliverables": [],
        "project_brief": ""
    }

    return result