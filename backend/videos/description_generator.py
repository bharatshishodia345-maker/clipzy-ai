import textwrap


def generate_description(title, text, hashtags):

    short_text = text.strip()

    if len(short_text) > 220:
        short_text = short_text[:220] + "..."

    description = f"""
🎬 {title}

📖 Summary
{short_text}

🔥 Learn something new every day with AI Video Automation.

👍 Like | Share | Subscribe

{" ".join(hashtags)}
"""

    return textwrap.dedent(description).strip()