"""
Vérifie et installe Ollama si absent, puis s'assure que le modèle est disponible.
Appelé au premier lancement ou via `standup --setup`.
"""

import shutil
import subprocess
import sys


def check_ollama_installed() -> bool:
    return shutil.which("ollama") is not None


def install_ollama() -> None:
    print("⬇️  Ollama non trouvé. Installation en cours...")
    try:
        result = subprocess.run(
            ["curl", "-fsSL", "https://ollama.com/install.sh"],
            capture_output=True,
            text=True,
            check=True,
        )
        subprocess.run(["sh"], input=result.stdout, text=True, check=True)
        print("✅ Ollama installé avec succès.")
    except subprocess.CalledProcessError as exc:
        print(f"❌ Échec de l'installation d'Ollama : {exc}")
        sys.exit(1)


def pull_model_if_needed(model_name: str) -> None:
    result = subprocess.run(["ollama", "list"], capture_output=True, text=True)
    if model_name not in result.stdout:
        print(f"⬇️  Téléchargement du modèle {model_name}...")
        try:
            subprocess.run(["ollama", "pull", model_name], check=True)
            print(f"✅ Modèle {model_name} prêt.")
        except subprocess.CalledProcessError as exc:
            print(f"❌ Impossible de télécharger {model_name} : {exc}")
            sys.exit(1)
    else:
        print(f"✅ Modèle {model_name} déjà disponible.")


def ensure_setup(model_name: str) -> None:
    if not check_ollama_installed():
        install_ollama()
    pull_model_if_needed(model_name)
