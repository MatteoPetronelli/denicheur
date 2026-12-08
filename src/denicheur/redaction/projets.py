"""Catalogue des projets (`profile/liens.md`) et choix de celui à citer.

Le choix est fait en code, pas par le modèle : llama3.1:8b revenait presque toujours au même projet.
Module sans dépendance vers les prompts : la notation et la rédaction l'importent toutes les deux.
"""

import re
import zlib
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from denicheur.models import Offre
from denicheur.pipeline.normalize import normaliser_texte

LIENS = Path(__file__).resolve().parents[3] / "profile" / "liens.md"
_PREFIXE = "projet "
# « next.js », « c++ » restent entiers ; la ponctuation de fin de phrase est écartée.
_MOT = re.compile(r"[a-z0-9+#]+(?:\.[a-z0-9]+)*")
_COURTS = frozenset({"ia", "ai", "c#", "go"})  # les autres mots de moins de 3 lettres sont du français
# Mots d'une liste de technologies qui figurent dans presque toute annonce : ils ne départagent rien.
_MOTS_VIDES = frozenset(
    """les des une pour avec dans sur api application applications interface local tableau bord
    terminal developpement logiciel web""".split()  # noqa: SIM905
)


class Projet(NamedTuple):
    nom: str
    url: str  # vide pour un dépôt privé : le projet est citable, sans lien
    description: str = ""  # « technologies ; ce que ça montre »


def lire_projets(chemin: Path = LIENS) -> tuple[Projet, ...]:
    """Lignes `projet <nom>: <url> | <description>` ; description facultative."""
    try:
        lignes = chemin.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ()
    projets = []
    for ligne in lignes:
        cle, _, reste = ligne.partition(":")
        cle = cle.strip()
        url, _, description = (morceau.strip() for morceau in reste.partition("|"))
        if cle.lower().startswith(_PREFIXE) and (url or description):
            projets.append(Projet(cle[len(_PREFIXE) :].strip(), url, description))
    return tuple(projets)


def _mots(texte: str) -> set[str]:
    return {
        m
        for m in _MOT.findall(normaliser_texte(texte))
        if (len(m) >= 3 or m in _COURTS) and m not in _MOTS_VIDES
    }


def choisir_projet(cible: str, catalogue: Sequence[Projet]) -> Projet | None:
    """Le projet dont les technologies (avant le « ; ») recoupent le plus la cible."""
    if not catalogue:
        return None
    mots = _mots(cible)
    notes = [len(mots & _mots(p.description.partition(";")[0])) for p in catalogue]
    meilleurs = [p for p, note in zip(catalogue, notes, strict=True) if note == max(notes)]
    # À égalité (souvent : annonce courte, activité d'entreprise) : stable pour une cible, varié entre cibles.
    return meilleurs[zlib.crc32(cible.encode()) % len(meilleurs)]


def projet_pour_offre(offre: Offre, catalogue: Sequence[Projet]) -> Projet | None:
    """Même texte à la notation et à la rédaction : Telegram annonce le projet que la lettre citera."""
    return choisir_projet(f"{offre.titre}\n{offre.description}", catalogue)
