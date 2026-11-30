"""Ollama à la demande : démarré avant les appels LLM, arrêté après (il garde ~2 Go de RAM au repos)."""

import contextlib
import os
import shutil
import subprocess
import time
from collections.abc import Iterator

import httpx

ATTENTE_MAX_S = 30
PAS_S = 0.5
CREATE_NO_WINDOW = 0x08000000


def _pret(url: str) -> bool:
    try:
        return httpx.get(f"{url}/api/version", timeout=2).is_success
    except httpx.HTTPError:
        return False


def _executable() -> str | None:
    # La tâche planifiée peut avoir un PATH réduit : on essaie aussi l'installation par défaut.
    trouve = shutil.which("ollama")
    if trouve:
        return trouve
    defaut = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama.exe")
    return defaut if os.path.isfile(defaut) else None


@contextlib.contextmanager
def ollama_actif(url: str) -> Iterator[None]:
    """Garantit un Ollama joignable dans le bloc ; n'arrête que celui qu'on a lancé."""
    exe = None if _pret(url) else _executable()
    if exe is None:  # déjà lancé par l'utilisateur, ou introuvable : les appels LLM échoueront comme avant
        yield
        return
    proc = subprocess.Popen(
        [exe, "serve"],
        creationflags=CREATE_NO_WINDOW,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(int(ATTENTE_MAX_S / PAS_S)):
            if _pret(url):
                break
            time.sleep(PAS_S)
        yield
    finally:
        # /T : « ollama serve » lance un sous-processus « runner » qui garde le modèle en RAM.
        subprocess.run(
            ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
