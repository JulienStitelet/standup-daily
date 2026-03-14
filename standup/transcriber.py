from faster_whisper import WhisperModel

from standup.config import WHISPER_MODEL
from standup.context_store import get_translate, get_whisper_prompt


def load_model():
    """Load the Whisper model into RAM — call once at startup."""
    print(f"⏳ Loading Whisper model ({WHISPER_MODEL})...", end=" ", flush=True)
    model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
    return model


def transcribe(model: WhisperModel, audio_path: str) -> str:
    """
    Transcribe audio and return the text.
    With task="translate", Whisper auto-detects the source language
    and outputs English directly in a single pass.
    The initial_prompt is loaded live from context_store so that any
    terms added by the user are picked up immediately.
    """
    task = "translate" if get_translate() else "transcribe"
    segments, _info = model.transcribe(
        audio_path,
        task=task,
        initial_prompt=get_whisper_prompt(),
    )
    text = " ".join(segment.text for segment in segments).strip()
    return text
