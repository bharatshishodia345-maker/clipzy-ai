import re

HASHTAG_MAP = {

    "git": ["#git", "#github", "#versioncontrol"],

    "github": ["#github", "#git"],

    "python": ["#python", "#coding", "#programming"],

    "django": ["#django", "#python", "#webdevelopment"],

    "ai": ["#ai", "#artificialintelligence", "#machinelearning"],

    "machine learning": ["#machinelearning", "#ai"],

    "coding": ["#coding", "#developer"],

    "programming": ["#programming", "#developer"],

    "interview": ["#interview", "#job", "#career"],

    "job": ["#job", "#career"],

    "business": ["#business", "#startup"],

    "startup": ["#startup", "#entrepreneur"],

}

DEFAULT_TAGS = [

    "#shorts",

    "#viral",

    "#trending",

    "#technology"

]


def generate_hashtags(text):

    text = text.lower()

    tags = set(DEFAULT_TAGS)

    for keyword, values in HASHTAG_MAP.items():

        if keyword in text:

            tags.update(values)

    return list(tags)