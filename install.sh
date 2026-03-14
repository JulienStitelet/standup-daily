#!/usr/bin/env bash
# install.sh — Installation de standup-daily (macOS)
set -euo pipefail

VENV_DIR="$(pwd)/.venv"

echo ""
echo "🚀 Installation de standup-daily..."
echo ""

# ── Trouver Python 3.11+ ───────────────────────────────────────────────────
PYTHON=""
for candidate in python3.13 python3.12 python3.11 python3; do
    if command -v "$candidate" &>/dev/null; then
        if "$candidate" -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" 2>/dev/null; then
            PYTHON="$candidate"
            break
        fi
    fi
done

if [[ -z "$PYTHON" ]]; then
    echo "❌ Python 3.11+ introuvable."
    echo "→ Installe-le avec : brew install python@3.11"
    exit 1
fi

py_version=$("$PYTHON" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "✅ Python $py_version détecté ($PYTHON)."

# ── Vérifier / installer Ollama ────────────────────────────────────────────
if command -v ollama &>/dev/null; then
    echo "✅ Ollama déjà installé."
else
    echo "⬇️  Ollama non trouvé. Installation via le script officiel..."
    curl -fsSL https://ollama.com/install.sh | sh
    echo "✅ Ollama installé."
fi

# ── Créer le venv si absent ────────────────────────────────────────────────
echo ""
if [[ ! -d "$VENV_DIR" ]]; then
    echo "🐍 Création du virtualenv dans .venv ..."
    "$PYTHON" -m venv "$VENV_DIR"
else
    echo "🐍 Virtualenv .venv déjà existant."
fi

# ── Installer les dépendances dans le venv ─────────────────────────────────
echo "📦 Installation des dépendances Python..."
"$VENV_DIR/bin/pip" install --upgrade pip -q
"$VENV_DIR/bin/pip" install -e .

# ── Créer un wrapper standup dans /usr/local/bin ───────────────────────────
WRAPPER="/usr/local/bin/standup"
echo ""
echo "🔗 Création du wrapper $WRAPPER ..."
sudo tee "$WRAPPER" > /dev/null <<EOF
#!/usr/bin/env bash
exec "$(pwd)/.venv/bin/standup" "\$@"
EOF
sudo chmod +x "$WRAPPER"
echo "✅ Commande 'standup' disponible globalement."

# ── Télécharger le modèle Ollama par défaut ────────────────────────────────
DEFAULT_MODEL="llama3.2:3b"
echo ""
echo "⬇️  Vérification du modèle Ollama ($DEFAULT_MODEL)..."
if ollama list 2>/dev/null | grep -q "${DEFAULT_MODEL%%:*}"; then
    echo "✅ Modèle $DEFAULT_MODEL déjà disponible."
else
    echo "📥 Téléchargement du modèle $DEFAULT_MODEL (~2 GB)..."
    if ollama pull "$DEFAULT_MODEL"; then
        echo "✅ Modèle $DEFAULT_MODEL prêt."
    else
        echo "⚠️  Échec du téléchargement (Ollama est-il lancé ?)."
        echo "   Lance 'ollama serve' puis : ollama pull $DEFAULT_MODEL"
    fi
fi

echo ""
echo "✅ Installation terminée !"
echo ""
echo "  Pour lancer Ollama (dans un terminal séparé) :"
echo "    ollama serve"
echo ""
echo "  Pour lancer ton standup :"
echo "    standup"
echo ""
