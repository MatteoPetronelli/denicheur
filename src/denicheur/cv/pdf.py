"""HTML vers PDF avec Edge en mode headless : déjà installé, sans dépendance."""

import shutil
import subprocess
import tempfile
from pathlib import Path

from denicheur.cv.gabarit import ErreurCv

_EMPLACEMENTS = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)
ECHEC = "Le PDF du CV n'a pas pu être créé"


def trouver_edge(configure: str | None) -> str | None:
    """Le chemin configuré s'il existe ; sinon les emplacements habituels, puis le PATH."""
    if configure:
        return configure if Path(configure).is_file() else None
    return next((c for c in _EMPLACEMENTS if Path(c).is_file()), None) or shutil.which("msedge")


def imprimer_pdf(html: Path, pdf: Path, edge: str | None = None) -> None:
    """Écrit `pdf` à partir du fichier `html` (ses images relatives sont à côté de lui)."""
    navigateur = trouver_edge(edge)
    if navigateur is None:
        raise ErreurCv(f"{ECHEC} : Edge introuvable")
    if pdf.exists():
        raise ErreurCv(f"{ECHEC} : un fichier porte déjà ce nom")
    # Profil jetable : ne touche pas à la session Edge de l'utilisateur.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profil:
        try:
            resultat = subprocess.run(
                [
                    navigateur,
                    "--headless=new",
                    "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--user-data-dir={profil}",
                    f"--print-to-pdf={pdf.resolve()}",
                    html.resolve().as_uri(),
                ],
                capture_output=True,
                timeout=60,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except (OSError, subprocess.SubprocessError):
            raise ErreurCv(ECHEC) from None
    if resultat.returncode != 0 or not pdf.is_file():
        raise ErreurCv(ECHEC)
