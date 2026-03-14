"""
Persistent storage for Whisper and tech context lists.
Saved to ~/.standup_daily/context.json — survives reinstalls and directory changes.
"""

import json
from pathlib import Path

CONTEXT_FILE = Path.home() / ".standup_daily" / "context.json"

_DEFAULT_WHISPER_TERMS = [
    "JIRA", "Jenkins", "ticket", "sprint", "PR", "pull request",
    "merge", "deploy", "pipeline", "branch", "commit", "staging",
    "production", "hotfix", "CI/CD", "standup",
]

_DEFAULT_TECH_ENTRIES = [
    "JIRA = issue and ticket tracking tool",
    "Jenkins = CI/CD automation server for builds and deployments",
    "PR = pull request, a code review process",
    "Standup = daily 15-minute team sync meeting",
    "Tickets = tasks tracked in JIRA",
]


def _load() -> dict:
    if CONTEXT_FILE.exists():
        with open(CONTEXT_FILE, encoding="utf-8") as f:
            data = json.load(f)
        # Migrate older files that don't have the settings key yet
        data.setdefault("settings", {"translate": False})
        return data
    return {
        "whisper_terms": list(_DEFAULT_WHISPER_TERMS),
        "tech_entries": list(_DEFAULT_TECH_ENTRIES),
        "settings": {"translate": False},
    }


def _save(data: dict) -> None:
    CONTEXT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CONTEXT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Read ──────────────────────────────────────────────────────────────────

def list_whisper_terms() -> list[str]:
    return _load()["whisper_terms"]


def list_tech_entries() -> list[str]:
    return _load()["tech_entries"]


def get_whisper_prompt() -> str:
    """Comma-joined string for Whisper initial_prompt."""
    return ", ".join(_load()["whisper_terms"])


def get_system_prompt() -> str:
    """Full system prompt for Ollama, with current tech context injected."""
    entries = _load()["tech_entries"]
    tech_context = " ".join(e if e.endswith(".") else e + "." for e in entries)
    return (
        f"Context: the speaker is a software developer. {tech_context} "
        "You are a standup meeting assistant. "
        "Always respond in English, regardless of the input language. "
        "Summarize the following text based STRICTLY on what was said. "
        "Do NOT add any commentary, advice, suggestions, or content that was not explicitly mentioned. "
        "Extract only the facts: what was done yesterday (past) and what will be done today (future). "
        "Express it slightly more clearly than spoken, but do not add or invent anything. "
        "Be concise, 5-10 lines maximum."
    )


# ── Settings ──────────────────────────────────────────────────────────────

def get_translate() -> bool:
    """True = Whisper translates to English. False = keeps source language."""
    return _load()["settings"].get("translate", False)


def set_translate(value: bool) -> None:
    data = _load()
    data["settings"]["translate"] = value
    _save(data)


# ── Write ─────────────────────────────────────────────────────────────────

def add_whisper_terms(terms: list[str]) -> list[str]:
    """Add terms (dedup). Returns list of actually added terms."""
    data = _load()
    existing = {t.lower() for t in data["whisper_terms"]}
    added = []
    for t in terms:
        t = t.strip()
        if t and t.lower() not in existing:
            data["whisper_terms"].append(t)
            existing.add(t.lower())
            added.append(t)
    _save(data)
    return added


def remove_whisper_term(idx: int) -> str:
    data = _load()
    removed = data["whisper_terms"].pop(idx)
    _save(data)
    return removed


def add_tech_entry(entry: str) -> None:
    data = _load()
    data["tech_entries"].append(entry.strip())
    _save(data)


def remove_tech_entry(idx: int) -> str:
    data = _load()
    removed = data["tech_entries"].pop(idx)
    _save(data)
    return removed
