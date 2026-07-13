import random

TEMPLATES = [

    "{topic} Explained in 60 Seconds",

    "Top {topic} Tips You Must Know",

    "Biggest {topic} Mistake",

    "{topic} Shortcut Nobody Tells You",

    "Learn {topic} Fast",

    "{topic} Interview Question",

    "Best {topic} Trick",

    "Don't Learn {topic} Like This",

    "{topic} Crash Course",

    "Master {topic} in Minutes",

]

KEYWORDS = {

    "git": "Git",

    "github": "GitHub",

    "python": "Python",

    "django": "Django",

    "ai": "Artificial Intelligence",

    "machine learning": "Machine Learning",

    "coding": "Coding",

    "programming": "Programming",

    "job": "Career",

    "interview": "Interview",

    "money": "Money",

    "business": "Business",

    "startup": "Startup",

}


def generate_title(text):

    lower = text.lower()

    topic = "Programming"

    for keyword, value in KEYWORDS.items():

        if keyword in lower:

            topic = value

            break

    return random.choice(TEMPLATES).format(topic=topic)