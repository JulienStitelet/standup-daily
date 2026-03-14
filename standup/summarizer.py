import sys

import requests
from requests.exceptions import ConnectionError, Timeout

from standup.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from standup.context_store import get_system_prompt


def check_ollama() -> bool:
    """Check that Ollama is responding on the local port."""
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        return resp.status_code == 200
    except (ConnectionError, Timeout):
        return False


def summarize(text: str) -> str:
    """Send the transcript to Ollama and return the summary."""
    payload = {
        "model": OLLAMA_MODEL,
        "system": get_system_prompt(),
        "prompt": text,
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
        print(f"\n❌ Ollama is not responding on {OLLAMA_BASE_URL}")
        print("→ Start it with: ollama serve")
        sys.exit(1)
    except requests.HTTPError as exc:
        if exc.response is not None and exc.response.status_code == 404:
            print(f"\n❌ Model '{OLLAMA_MODEL}' not found in Ollama.")
            try:
                tags = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3).json()
                models = [m["name"] for m in tags.get("models", [])]
                if models:
                    print(f"   Available models: {', '.join(models)}")
                    print(f"   → Update OLLAMA_MODEL in standup/config.py")
                else:
                    print(f"   → Download it with: ollama pull {OLLAMA_MODEL}")
            except Exception:
                print(f"   → Download it with: ollama pull {OLLAMA_MODEL}")
        else:
            print(f"\n❌ Ollama HTTP error: {exc}")
        sys.exit(1)
