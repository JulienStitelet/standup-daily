# standup-daily

A CLI tool for daily standup meetings: record your voice, transcribe it locally with Whisper, summarize it with a local LLM (Ollama), and save it as Markdown.

**Goal:** stop standups that drag on for an hour by forcing a short, structured summary.
Summaries accumulate over time for quarterly reviews.

## Requirements

- macOS (Apple Silicon or Intel)
- Python 3.11+
- [Ollama](https://ollama.com) (local LLM server)

## Installation

```bash
chmod +x install.sh
./install.sh
```

The script will:
- Detect Python 3.11+ automatically (Homebrew or system)
- Create an isolated virtual environment in `.venv/`
- Install all Python dependencies
- Install Ollama if not already present
- Download the default LLM model (`llama3.2:3b`, ~2 GB)
- Create a global `/usr/local/bin/standup` wrapper (requires sudo)

## Usage

Start Ollama in a separate terminal:

```bash
ollama serve
```

Then launch your standup from any directory:

```bash
standup
```

## Main menu

```
── What do you want to do? ──────────────────
  [SPACE]  New standup
  [S]      Show last standup
  [M]      Edit last standup
  [C]      Manage context
  [Q]      Quit
```

Press `Q` or `Ctrl+C` at any time to quit.

### [SPACE] — New standup

1. Press `[SPACE]` to start recording
2. Speak about what you did yesterday and what you plan to do today
3. Press `[SPACE]` to stop recording
4. Whisper transcribes the audio locally
5. Ollama generates a concise structured summary (strictly based on what you said — no added content)
6. The summary is displayed in the terminal
7. Everything is saved to `./standups/YYYY-MM-DD/standup.md`

### [S] — Show last standup

Displays the full content of the most recent standup file: raw transcript + summary.

### [M] — Edit last standup

1. The current summary is displayed
2. Press `[SPACE]` to record your correction or addition
3. Ollama applies only the requested modification, leaving everything else unchanged
4. The file is updated in place

### [C] — Manage context

Two lists can be managed entirely by voice:

#### Whisper recognition terms `[W]`

A list of technical keywords (tool names, acronyms, project names) that Whisper uses as hints to improve transcription accuracy. Without these, Whisper may mishear "JIRA" as "Tika Jira" or "Jenkins" as "Jen Kins".

- `[A]` Add terms by voice — say a comma-separated list of terms
- `[R]` Remove a term — the list is shown numbered, say the number to remove
- `[B]` Back

#### Tech context entries `[T]`

A list of definitions injected into the Ollama system prompt. Helps the model understand your tools and vocabulary when generating the summary.

- `[A]` Add an entry by voice — describe the tool (e.g. *"Docker is a containerization platform"*)
- `[R]` Remove an entry — the list is shown numbered, say the number to remove
- `[B]` Back

### [O] — Options (hidden, type `O` to access)

- `[T]` Toggle English translation on/off
  - **OFF (default):** Whisper transcribes in the source language; Ollama always outputs in English
  - **ON:** Whisper translates to English in a single pass before sending to Ollama

## Saved files

```
./standups/
└── 2026-03-14/
    └── standup.md
```

Each file contains:
- The date
- Raw transcript
- LLM-generated summary (always in English)

## Persistent configuration

All settings are stored in `~/.standup_daily/context.json`:
- Whisper recognition terms
- Tech context entries
- Options (translate on/off)

This file survives reinstalls and works across all directories.

## Quarterly review

Accumulated Markdown files can be used for a quarterly summary:

```bash
cat standups/2026-0*/standup.md | ollama run llama3.2:3b "Write a quarterly summary..."
```

## Configuration

Edit `standup/config.py` to change core settings:

| Variable | Default | Description |
|---|---|---|
| `WHISPER_MODEL` | `"small"` | `tiny`, `base`, `small`, `medium`, `large-v2` |
| `OLLAMA_MODEL` | `"llama3.2:3b"` | Any installed Ollama model |
| `AUDIO_SAMPLERATE` | `16000` | Required by Whisper — do not change |
| `STANDUPS_DIR` | `"./standups"` | Save directory (relative to cwd) |

## Tech stack

| Component | Library |
|---|---|
| Audio recording | `sounddevice` + `soundfile` (16kHz mono) |
| Transcription | `faster-whisper` (local CPU, `small` model) |
| LLM | Ollama HTTP API (local, port 11434) |
| Key detection | `tty` + `termios` (macOS stdlib) |

## License

MIT
