import re


def clean_text(text):

    text = text.strip()

    text = re.sub(r"\s+", " ", text)

    return text


def word_count(text):

    return len(text.split())


def sentence_density(text):

    words = word_count(text)

    if words < 5:
        return 0

    if words < 10:
        return 1

    if words < 20:
        return 2

    return 3