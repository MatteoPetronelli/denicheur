"""Détecte un jeu en cours, pour reporter le run (Windows : `tasklist`)."""

import csv
import subprocess
from collections.abc import Callable, Sequence


def _tasklist() -> str:
    return subprocess.run(
        ["tasklist", "/FO", "CSV", "/NH"],
        capture_output=True,
        text=True,
        errors="replace",  # sortie dans la page de code de la console, pas forcément celle de Python
        timeout=30,
        check=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    ).stdout


def jeu_en_cours(jeux: Sequence[str], lister: Callable[[], str] = _tasklist) -> str | None:
    """Premier jeu de la liste présent parmi les processus, tel que configuré, sinon None."""
    if not jeux:
        return None
    try:
        sortie = lister()
    except (OSError, subprocess.SubprocessError):
        return None  # une détection en panne ne doit jamais bloquer la collecte
    actifs = {ligne[0].casefold() for ligne in csv.reader(sortie.splitlines()) if ligne}
    return next((jeu for jeu in jeux if jeu.casefold() in actifs), None)
