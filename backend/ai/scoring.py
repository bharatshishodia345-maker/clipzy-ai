from .utils import sentence_density

IMPORTANT_PATTERNS = [
    "important",
    "must",
    "secret",
    "tip",
    "hack",
    "money",
    "career",
    "job",
    "success",
    "python",
    "ai",
    "learn",
    "business",
    "warning",
    "mistake",
    "bhai",
    "jaruri",
    "dhyan",
]

def importance_score(text):

    score = 0

    text = text.lower()

    for word in IMPORTANT_PATTERNS:

        if word in text:
            score += 2

    return score


def total_score(text):

    score = 0

    score += importance_score(text)

    score += sentence_density(text)

    return score