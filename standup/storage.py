import os
from datetime import date


def save_standup(raw_text: str, summary: str, standups_dir: str = "./standups") -> str:
    """
    Save the raw transcript and summary to a dated Markdown file.
    Returns the path of the created file.
    """
    today = date.today()
    dir_path = os.path.join(standups_dir, today.strftime("%Y-%m-%d"))
    os.makedirs(dir_path, exist_ok=True)

    file_path = os.path.join(dir_path, "standup.md")

    content = f"""# Standup — {today.strftime("%Y-%m-%d")}

## Raw transcript

{raw_text}

## Summary

{summary}
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    return file_path
