"""Fichiers d'un CV dans les dossiers de l'utilisateur, sans jamais écraser un fichier existant."""

from collections.abc import Callable
from pathlib import Path

from denicheur.cv.gabarit import ErreurCv
from denicheur.redaction.documents import _assainir

# Valeurs par défaut ; `CV_SOURCES_DIR` et `CV_PDF_DIR` dans l'environnement les remplacent.
DOSSIER_SOURCES = Path.home() / "Desktop" / "Matteo" / "CV" / "Sources"
DOSSIER_PDF = Path.home() / "Desktop" / "Matteo" / "CV" / "PDF" / "Par entreprise"


def ecrire_cv(
    html: str,
    entreprise: str | None,
    nom: str,
    dossier_sources: Path,
    dossier_pdf: Path,
    imprimer: Callable[[Path, Path], None],
) -> tuple[Path, Path | None, str | None]:
    """(HTML, PDF, raison) ; sans PDF, le HTML reste et la raison est donnée."""
    if not dossier_sources.is_dir() or not dossier_pdf.is_dir():
        raise ErreurCv("Dossier des CV introuvable")
    societe = _assainir(entreprise or "")
    slug = societe.lower().replace(" ", "_") or "candidature"
    base = f"CV {_assainir(nom)} - {societe}" if societe else f"CV {_assainir(nom)}"
    try:
        for n in range(1, 1000):
            suffixe = "" if n == 1 else f" ({n})"
            # À côté de photoCV.jpg : le gabarit référence l'image par un chemin relatif.
            source = dossier_sources / f"cv_{slug}{suffixe}.html"
            pdf = dossier_pdf / f"{base}{suffixe}.pdf"
            if pdf.exists():
                continue
            try:
                with open(source, "xb") as f:
                    f.write(html.encode("utf-8"))
            except FileExistsError:
                continue
            try:
                imprimer(source, pdf)
            except ErreurCv as e:
                return source, None, str(e)
            return source, pdf, None
    except OSError:
        raise ErreurCv("Écriture impossible dans les dossiers des CV") from None
    raise ErreurCv("Trop de CV portant le même nom")
