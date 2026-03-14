# Whisper model: "tiny", "base", "small", "medium", "large-v2"
WHISPER_MODEL = "small"

# "translate": Whisper auto-detects language and outputs English in one pass
WHISPER_TASK = "translate"

# Ollama
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.2:3b"

# Audio — 16kHz mono required by Whisper
AUDIO_SAMPLERATE = 16000
AUDIO_CHANNELS = 1

# Save directory (relative to current working directory)
STANDUPS_DIR = "./standups"

# Whisper terms and tech context entries are managed via the [C] menu
# and persisted in ~/.standup_daily/context.json
