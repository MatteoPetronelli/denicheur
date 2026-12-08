"""Gabarit HTML de l'utilisateur : repères en commentaires, tout le reste recopié tel quel."""

import re
from collections.abc import Sequence
from html import escape
from pathlib import Path

_BLOC = re.compile(r"<!-- projet:(?P<nom>[^>]+?) -->.*?<!-- /projet -->", re.S)
_ZONES = ("accroche", "recherche")


class ErreurCv(Exception):
    """Message en français, sans chemin ni donnée personnelle."""


def _zone(nom: str) -> re.Pattern[str]:
    return re.compile(rf"(<!-- {nom} -->)(.*?)(<!-- /{nom} -->)", re.S)


def noms_projets(html: str) -> list[str]:
    return [bloc["nom"] for bloc in _BLOC.finditer(html)]


def lire_gabarit(chemin: Path) -> str:
    """Le gabarit, une fois vérifiés ses repères et l'ordre de lecture pour les ATS."""
    try:
        html = chemin.read_text(encoding="utf-8")
    except OSError:
        raise ErreurCv("Gabarit du CV introuvable") from None
    for nom in _ZONES:
        if len(_zone(nom).findall(html)) != 1:
            raise ErreurCv(f"Gabarit du CV : repère « {nom} » absent ou en double")
    blocs = list(_BLOC.finditer(html))
    if len(blocs) < 2:
        raise ErreurCv("Gabarit du CV : il faut au moins deux blocs « projet »")
    if any(html[a.end() : b.start()].strip() for a, b in zip(blocs, blocs[1:], strict=False)):
        raise ErreurCv("Gabarit du CV : les blocs « projet » doivent se suivre")
    principal, laterale = html.find('class="main"'), html.find('class="sidebar"')
    if principal < 0 or 0 <= laterale < principal:
        raise ErreurCv("Gabarit du CV : le contenu principal doit précéder la barre latérale")
    return html


def remplir(html: str, *, accroche: str | None, recherche: str, projets: Sequence[str]) -> str:
    """Les blocs retenus, dans l'ordre demandé ; `accroche` None garde celle du gabarit."""
    blocs = {bloc["nom"]: bloc[0] for bloc in _BLOC.finditer(html)}
    debut = next(_BLOC.finditer(html)).start()
    fin = list(_BLOC.finditer(html))[-1].end()
    html = html[:debut] + "\n".join(blocs[nom] for nom in projets) + html[fin:]
    for nom, valeur in (("accroche", accroche), ("recherche", recherche)):
        if valeur is not None and (zone := _zone(nom).search(html)):
            html = html[: zone.start(2)] + escape(valeur) + html[zone.end(2) :]
    return html
