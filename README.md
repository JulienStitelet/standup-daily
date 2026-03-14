# standup-daily

CLI de standup meeting : enregistre ta voix, transcrit, résume avec un LLM local, sauvegarde.

**Objectif** : arrêter les standups qui durent 1h en forçant un résumé court et structuré.

## Prérequis

- macOS (Apple Silicon ou Intel)
- Python 3.11+
- [Ollama](https://ollama.com) (LLM local)

## Installation

```bash
chmod +x install.sh
./install.sh
```

Le script installe Ollama si absent et toutes les dépendances Python.

## Utilisation

Dans un premier terminal, lance Ollama :

```bash
ollama serve
```

Dans un second terminal, lance ton standup :

```bash
standup
```

**Flux :**
1. `[ESPACE]` → début enregistrement
2. Parle de ce que tu as fait hier et de ce que tu vas faire aujourd'hui
3. `[ESPACE]` → fin enregistrement
4. Transcription automatique (Whisper, traduit en anglais)
5. Résumé via Ollama (modèle Mistral par défaut)
6. Résumé affiché dans le terminal
7. Sauvegarde dans `./standups/YYYY-MM-DD/standup.md`

Appuie sur `q` ou `Ctrl+C` pour quitter à tout moment.

## Configuration

Tous les paramètres sont dans `standup/config.py` :

| Variable | Défaut | Description |
|---|---|---|
| `WHISPER_MODEL` | `"base"` | `tiny`, `base`, `small`, `medium`, `large-v2` |
| `WHISPER_TASK` | `"translate"` | `translate` (→ anglais) ou `transcribe` (langue source) |
| `OLLAMA_MODEL` | `"mistral"` | N'importe quel modèle Ollama installé |
| `AUDIO_SAMPLERATE` | `16000` | Requis par Whisper — ne pas modifier |
| `STANDUPS_DIR` | `"./standups"` | Dossier de sauvegarde |

## Structure des sauvegardes

```
./standups/
└── 2026-03-14/
    └── standup.md       ← date, transcription brute, résumé
```

## Bilan trimestriel

Les fichiers Markdown accumulés permettent de faire un bilan trimestriel :

```bash
# Concaténer tous les résumés du trimestre
cat standups/2026-0*/standup.md | ollama run mistral "Fais un bilan trimestriel..."
```

## Stack technique

- **Enregistrement** : `sounddevice` + `soundfile` (16kHz mono)
- **Transcription** : `faster-whisper` (local, CPU)
- **LLM** : Ollama (HTTP local, port 11434)
- **Détection touche** : `tty` + `termios` (stdlib macOS)
