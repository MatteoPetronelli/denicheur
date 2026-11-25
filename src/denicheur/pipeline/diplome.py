"""Niveau de diplôme exigé, lu dans le texte d'une offre."""

import re

from denicheur.pipeline.normalize import normaliser_texte as norm

# Un « master » seul n'en fait pas partie : Scrum Master, Master Data.
_HAUT = re.compile(
    r"(?<!\w)(bac ?\+ ?[45]|master ?[12]|m[12]|niveau master|ecole d'ingenieur|diplome d'ingenieur)(?!\w)"
)
_BAS = re.compile(r"(?<!\w)(bac ?\+ ?[23]|licence)(?!\w)")


def diplome_trop_eleve(texte: str) -> bool:
    """Vrai si le texte exige Bac+4/5 ou Master sans mentionner Bac+2, Bac+3 ou Licence (le bas prime)."""
    t = norm(texte)
    return _HAUT.search(t) is not None and _BAS.search(t) is None
