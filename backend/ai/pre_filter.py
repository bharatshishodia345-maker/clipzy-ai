IMPORTANT_WORDS = [
    "important", "secret", "hack", "money", "business",
    "job", "career", "ai", "python", "viral",
    "start", "learn", "success", "mistake",
    "bhai", "dhyan", "jaruri", "yaad", "galti"
]

def quick_score(text):
    score = 0

    text = text.lower()

    for word in IMPORTANT_WORDS:
        if word in text:
            score += 2

    score += text.count("!")

    score += text.count("?")

    score += len(text.split()) // 15

    return score