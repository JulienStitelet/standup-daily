"""
standup-daily entry point.

Keys at startup:
  [SPACE]  New standup
  [M]      Edit last standup
  [C]      Manage context (Whisper terms / Tech context)
  [O]      Options (translate on/off, ...)
  [Q]      Quit
"""

import re
import sys
import termios
import tty


# ── Terminal helpers ───────────────────────────────────────────────────────


def _read_key(valid: str) -> str:
    """Block until one of the valid keys is pressed. Returns the key (lowercase)."""
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        while True:
            ch = sys.stdin.read(1).lower()
            if ch in ("\x03",):  # Ctrl+C
                raise KeyboardInterrupt
            if ch in valid:
                return ch
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def _wait_for_space(message: str = "") -> None:
    if message:
        print(message, end="", flush=True)
    _read_key(" ")
    print()


# ── Recording helper ───────────────────────────────────────────────────────


def _record_and_transcribe(whisper_model, label: str = "") -> str:
    """Record audio (SPACE to start/stop) and return the transcript."""
    from standup.recorder import Recorder
    from standup.transcriber import transcribe

    recorder = Recorder()
    try:
        _wait_for_space(f"⏺  {label}Press [SPACE] to start recording... ")
        print("🔴 Recording... (press [SPACE] to stop)")
        recorder.start()
        _wait_for_space("")
        print("⏹  Recording stopped.")
        audio_path = recorder.stop()
        if not audio_path:
            print("❌ No audio recorded.")
            return ""
        print("📝 Transcribing...", end=" ", flush=True)
        text = transcribe(whisper_model, audio_path)
        print("✅")
        return text
    finally:
        recorder.cleanup()


# ── Feature: new standup ───────────────────────────────────────────────────


def _new_standup(whisper_model) -> None:
    from standup.config import OLLAMA_MODEL, STANDUPS_DIR
    from standup.storage import save_standup
    from standup.summarizer import summarize

    raw_text = _record_and_transcribe(whisper_model)
    if not raw_text.strip():
        print("❌ Empty transcription. Check your microphone.")
        return

    print(f"\n--- Raw transcript ---\n{raw_text}\n")
    print(f"🤖 Summarizing with Ollama ({OLLAMA_MODEL})...")
    summary = summarize(raw_text)
    print(f"\n--- Standup summary ---\n{summary}\n")

    file_path = save_standup(raw_text, summary, STANDUPS_DIR)
    print(f"💾 Saved to: {file_path}")


# ── Feature: show last standup ────────────────────────────────────────────


def _show_last_standup() -> None:
    from standup.editor import find_last_standup

    file_path = find_last_standup()
    if not file_path:
        print("❌ No standup found. Record one first.")
        return

    with open(file_path, encoding="utf-8") as f:
        content = f.read()

    print(f"\n📄 {file_path}\n")
    print(content.strip())
    print()


# ── Feature: edit last standup ─────────────────────────────────────────────


def _edit_last_standup(whisper_model) -> None:
    from standup.editor import apply_edit, find_last_standup, save_edit
    from standup.config import OLLAMA_MODEL

    file_path = find_last_standup()
    if not file_path:
        print("❌ No standup found. Record one first.")
        return

    print(f"\n📄 Last standup: {file_path}")
    with open(file_path, encoding="utf-8") as f:
        content = f.read()
    if "## Summary" in content:
        print("\n" + content.split("## Summary")[-1].strip() + "\n")

    edit_text = _record_and_transcribe(whisper_model, label="Describe your edit. ")
    if not edit_text.strip():
        print("❌ Empty transcription. Edit cancelled.")
        return

    print(f"\n📝 Edit request: {edit_text}\n")
    print(f"🤖 Applying edit with Ollama ({OLLAMA_MODEL})...")
    new_summary = apply_edit(file_path, edit_text)
    save_edit(file_path, new_summary)
    print(f"\n--- Updated summary ---\n{new_summary}\n")
    print(f"💾 Updated: {file_path}")


# ── Feature: manage context ────────────────────────────────────────────────


def _show_whisper_terms() -> None:
    from standup.context_store import list_whisper_terms

    terms = list_whisper_terms()
    print("\n📋 Whisper recognition terms:")
    for i, t in enumerate(terms, 1):
        print(f"  {i:2}. {t}")
    print()


def _show_tech_entries() -> None:
    from standup.context_store import list_tech_entries

    entries = list_tech_entries()
    print("\n📋 Tech context entries (sent to Ollama):")
    for i, e in enumerate(entries, 1):
        print(f"  {i:2}. {e}")
    print()


def _manage_whisper(whisper_model) -> None:
    from standup.context_store import add_whisper_terms, remove_whisper_term
    from standup.editor import parse_number_from_text

    while True:
        _show_whisper_terms()
        print("  [A] Add terms by voice   [R] Remove a term   [B] Back")
        key = _read_key("arb")
        print()

        if key == "b":
            break

        elif key == "a":
            raw = _record_and_transcribe(whisper_model, label="Say the terms to add. ")
            if not raw.strip():
                continue
            # Split on comma, "and", "et", semicolons
            parts = re.split(r"[,;]|\band\b|\bet\b", raw, flags=re.IGNORECASE)
            terms = [p.strip() for p in parts if p.strip()]
            added = add_whisper_terms(terms)
            if added:
                print(f"✅ Added: {', '.join(added)}")
            else:
                print("ℹ️  All terms already in list.")

        elif key == "r":
            _show_whisper_terms()
            raw = _record_and_transcribe(
                whisper_model, label="Say the number to remove. "
            )
            n = parse_number_from_text(raw)
            terms = __import__(
                "standup.context_store", fromlist=["list_whisper_terms"]
            ).list_whisper_terms()
            if n is None or not (1 <= n <= len(terms)):
                print(f"❌ Could not parse a valid number from: '{raw}'")
                continue
            removed = remove_whisper_term(n - 1)
            print(f"✅ Removed: {removed}")


def _manage_tech(whisper_model) -> None:
    from standup.context_store import (
        add_tech_entry,
        remove_tech_entry,
        list_tech_entries,
    )
    from standup.editor import parse_number_from_text

    while True:
        _show_tech_entries()
        print("  [A] Add entry by voice   [R] Remove an entry   [B] Back")
        key = _read_key("arb")
        print()

        if key == "b":
            break

        elif key == "a":
            raw = _record_and_transcribe(
                whisper_model, label="Describe the tool or term. "
            )
            if not raw.strip():
                continue
            add_tech_entry(raw)
            print(f"✅ Added: {raw}")

        elif key == "r":
            _show_tech_entries()
            raw = _record_and_transcribe(
                whisper_model, label="Say the number to remove. "
            )
            n = parse_number_from_text(raw)
            entries = list_tech_entries()
            if n is None or not (1 <= n <= len(entries)):
                print(f"❌ Could not parse a valid number from: '{raw}'")
                continue
            removed = remove_tech_entry(n - 1)
            print(f"✅ Removed: {removed}")


def _manage_options() -> None:
    from standup.context_store import get_translate, set_translate

    while True:
        translate = get_translate()
        status = "ON  ✅" if translate else "OFF ❌"
        print("\n── Options ──────────────────────────────────")
        print(f"  [T]  Translate to English: {status}")
        print(
            f"       {'Whisper translates FR/ES/... → EN' if translate else 'Whisper keeps the source language'}"
        )
        print("  [B]  Back")
        key = _read_key("tb")
        print()

        if key == "b":
            break
        elif key == "t":
            new_val = not translate
            set_translate(new_val)
            state = "ON" if new_val else "OFF"
            print(f"✅ Translate set to {state}.")


def _manage_context(whisper_model) -> None:
    while True:
        print("\n── Context manager ──────────────────────────")
        print("  [W] Whisper recognition terms")
        print("  [T] Tech context (Ollama)")
        print("  [B] Back to main menu")
        key = _read_key("wtb")
        print()

        if key == "b":
            break
        elif key == "w":
            _manage_whisper(whisper_model)
        elif key == "t":
            _manage_tech(whisper_model)


# ── Main ───────────────────────────────────────────────────────────────────


def main() -> None:
    # Printed immediately, before any heavy imports
    print("\n🎙️  standup-daily\n", flush=True)

    from standup.summarizer import check_ollama
    from standup.transcriber import load_model

    # Check Ollama
    print("🔍 Checking Ollama...", end=" ", flush=True)
    if not check_ollama():
        print(f"\n❌ Ollama is not responding.")
        print("→ Start it with: ollama serve")
        sys.exit(1)
    print("✅")

    # Load Whisper model once
    model = load_model()
    print("✅\n")

    try:
        while True:
            print("── What do you want to do? ──────────────────")
            print("  [SPACE]  New standup")
            print("  [S]      Show last standup")
            print("  [M]      Edit last standup")
            print("  [C]      Manage context")
            print("  [Q]      Quit")
            key = _read_key(" smcoq")
            print()

            if key == "q":
                print("👋 Bye!")
                break
            elif key == " ":
                _new_standup(model)
            elif key == "s":
                _show_last_standup()
            elif key == "m":
                _edit_last_standup(model)
            elif key == "o":
                _manage_options()
            elif key == "c":
                _manage_context(model)

            print()

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted.")


if __name__ == "__main__":
    main()
