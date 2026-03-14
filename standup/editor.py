"""
Edit the last saved standup via a voice modification request.
"""

import glob
import os
import re

from standup.config import STANDUPS_DIR, OLLAMA_BASE_URL, OLLAMA_MODEL


def find_last_standup() -> str | None:
    """Return the path of the most recent standup.md, or None."""
    pattern = os.path.join(STANDUPS_DIR, "*/standup.md")
    files = sorted(glob.glob(pattern))
    return files[-1] if files else None


def apply_edit(file_path: str, edit_transcript: str) -> str:
    """
    Send the current summary + the voice edit request to Ollama.
    Returns the updated summary text.
    """
    import requests
    from requests.exceptions import ConnectionError, Timeout
    import sys

    with open(file_path, encoding="utf-8") as f:
        current_content = f.read()

    # Extract existing summary section
    if "## Summary" in current_content:
        current_summary = current_content.split("## Summary")[-1].strip()
    else:
        current_summary = current_content.strip()

    system = (
        "You are a standup meeting assistant. "
        "Always respond in English, regardless of the input language. "
        "Apply ONLY the requested modification to the standup summary. "
        "Keep all other content strictly unchanged. "
        "Return only the updated summary text in English, no preamble."
    )
    prompt = (
        f"Current standup summary:\n\n{current_summary}\n\n"
        f"Modification requested (transcribed from voice):\n{edit_transcript}\n\n"
        "Return the full updated summary in English."
    )
    payload = {
        "model": OLLAMA_MODEL,
        "system": system,
        "prompt": prompt,
        "stream": False,
    }
    try:
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json=payload,
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["response"].strip()
    except (ConnectionError, Timeout):
        print(f"\n❌ Ollama is not responding. Start it with: ollama serve")
        sys.exit(1)


def save_edit(file_path: str, new_summary: str) -> None:
    """Replace the Summary section in the standup.md file."""
    with open(file_path, encoding="utf-8") as f:
        content = f.read()

    if "## Summary" in content:
        before = content[: content.index("## Summary")]
        updated = before + f"## Summary\n\n{new_summary}\n"
    else:
        updated = content + f"\n## Summary\n\n{new_summary}\n"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(updated)


def parse_number_from_text(text: str) -> int | None:
    """Extract the first integer found in a transcribed string."""
    # Handle spoken numbers
    spoken = {
        "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "un": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5,
        "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10,
    }
    lower = text.lower().strip()
    for word, num in spoken.items():
        if re.search(rf"\b{word}\b", lower):
            return num
    match = re.search(r"\d+", text)
    return int(match.group()) if match else None
