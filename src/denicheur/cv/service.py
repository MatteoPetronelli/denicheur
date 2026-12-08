"""CV adapté : le code choisit les projets, le modèle n'écrit que l'accroche d'alternance."""

import logging
import re
from dataclasses import dataclass
from html import unescape
from pathlib import Path

import httpx
from pydantic import BaseModel, ValidationError

from denicheur.config import LLMConfig
from denicheur.cv.gabarit import ErreurCv, lire_gabarit, noms_projets, remplir
from denicheur.models import Piste
from denicheur.pipeline.normalize import normaliser_texte
from denicheur.redaction.cible import Cible
from denicheur.redaction.projets import Projet, choisir_projet, lire_projets
from denicheur.redaction.prompts import _DISPONIBILITE, PROFILE, ProfilManquant
from denicheur.redaction.service import RedactionInvalide, appeler_ollama
from denicheur.scoring.prompts import MAX_DESCRIPTION, _nettoyer

log = logging.getLogger(__name__)

_RECHERCHES = {
    Piste.STAGE: "Recherche de stage - Développeur Web & IA (2 à 6 mois)",
    Piste.ALTERNANCE: "Recherche d'alternance - Développeur Web (1 an)",
}
# Texte validé par l'utilisateur : en stage, l'accroche dit l'attitude et ne dépend pas de l'offre.
_ACCROCHE_STAGE = (
    "Étudiant en 3ème année de Bachelor Informatique, curieux, motivé et passionné par le développement "
    "web et l'intelligence artificielle, je recherche un stage de 2 à 6 mois à partir de janvier 2027. "
    "Je souhaite apporter une aide concrète à votre équipe et m'investir pleinement dans vos projets."
)
CARACTERES = (200, 600)
PHRASES = (2, 3)
# Technologies qu'une offre réclame souvent : en citer une que le candidat n'a pas serait un mensonge.
# « vue » seul est du français : seules « vue.js » et « vuejs » sont reconnues.
_TECHNOS = frozenset(
    """java javascript typescript python rust golang c++ c# php ruby scala kotlin swift cobol dart perl
    matlab react angular vue.js vuejs svelte sveltekit next.js nuxt node.js nodejs express django flask
    fastapi spring laravel symfony rails flutter docker kubernetes terraform ansible jenkins aws azure gcp
    linux sql postgresql mysql mongodb redis oracle kafka spark hadoop tensorflow pytorch salesforce sap
    wordpress drupal jquery graphql tailwind bootstrap figma tauri blazor unity android ios""".split()  # noqa: SIM905
)
_MOT = re.compile(r"[a-z0-9+#]+(?:\.[a-z0-9]+)*")
_SYSTEME = """\
Tu rédiges l'accroche placée en tête du CV d'un étudiant, à la première personne, en français.
Réponds uniquement par un JSON {{"accroche": "…"}}.
Règles :
- 2 ou 3 phrases, entre 250 et 450 caractères.
- Commence par « Étudiant en 3ème année de Bachelor Informatique ».
- Reprends le vocabulaire de l'offre seulement quand il correspond à une compétence du profil ou des \
projets. Ne cite jamais une technologie que le candidat n'a pas, même si l'offre la demande.
- N'invente ni expérience, ni diplôme, ni chiffre.
- Termine par ce que le candidat recherche, avec la disponibilité donnée.
- Aucun superlatif, aucune formule creuse.

## Profil du candidat
{profil}
"""


class _Reponse(BaseModel):
    accroche: str


@dataclass(frozen=True)
class CvGenere:
    html: str
    projets: tuple[str, str]
    accroche_repli: bool  # vrai : l'accroche du gabarit a été gardée


def _technos(texte: str) -> set[str]:
    return set(_MOT.findall(normaliser_texte(texte))) & _TECHNOS


def _defaut(accroche: str, permises: set[str]) -> str | None:
    """Pourquoi l'accroche est refusée, ou None."""
    if not CARACTERES[0] <= len(accroche) <= CARACTERES[1]:
        return f"elle fait {len(accroche)} caractères au lieu de {CARACTERES[0]} à {CARACTERES[1]}"
    phrases = len(re.split(r"(?<=[.!?])\s+", accroche))
    if not PHRASES[0] <= phrases <= PHRASES[1]:
        return f"elle compte {phrases} phrases au lieu de 2 ou 3"
    if inventees := _technos(accroche) - permises:
        return f"elle cite des technologies absentes du profil : {', '.join(sorted(inventees))}"
    return None


def _accroche(
    llm: LLMConfig, http: httpx.Client, systeme: str, utilisateur: str, permises: set[str]
) -> str | None:
    """Deux essais ; None si aucun n'est utilisable. Ollama arrêté remonte à l'appelant."""
    demande = utilisateur
    for _ in range(2):
        try:
            brut = appeler_ollama(llm, http, systeme, demande, _Reponse.model_json_schema())
            accroche = " ".join(_Reponse.model_validate_json(brut).accroche.split())
            accroche = re.sub(r"\bAI\b", "intelligence artificielle", accroche)
        except (RedactionInvalide, ValidationError) as e:
            defaut: str | None = "ce n'était pas le JSON demandé"
            log.info("accroche de CV refusée : %s", type(e).__name__)
        else:
            defaut = _defaut(accroche, permises)
            if defaut is None:
                return accroche
            log.info("accroche de CV refusée : %s", defaut)
        demande = f"{utilisateur}\n\nTa réponse précédente a été refusée : {defaut}. Recommence."
    return None


def _deux_projets(texte_cible: str, eligibles: list[Projet]) -> tuple[Projet, Projet]:
    premier = choisir_projet(texte_cible, eligibles)
    second = choisir_projet(texte_cible, [p for p in eligibles if p != premier])
    if premier is None or second is None:
        raise ErreurCv("Gabarit du CV : il faut au moins deux blocs de projets présents au catalogue")
    return premier, second


def generer_cv(
    cible: Cible,
    piste: Piste,
    texte_cible: str,
    *,
    llm: LLMConfig,
    http: httpx.Client,
    gabarit: Path,
    dossier: Path = PROFILE,
) -> CvGenere:
    """Le CV en HTML. `texte_cible` : titre et description de l'offre, ou nom et activité."""
    html = lire_gabarit(gabarit)
    try:
        profil = (dossier / "profil.md").read_text(encoding="utf-8").strip()
    except OSError:
        raise ProfilManquant("Fichier de profil introuvable : profil.md") from None
    catalogue = lire_projets(dossier / "liens.md")
    blocs = {normaliser_texte(nom): nom for nom in noms_projets(html)}
    projets = _deux_projets(texte_cible, [p for p in catalogue if normaliser_texte(p.nom) in blocs])
    recherche = _RECHERCHES.get(piste, _RECHERCHES[Piste.ALTERNANCE])
    # Le gabarit n'est jamais envoyé : il sert seulement ici à savoir ce que le candidat annonce déjà.
    visible = unescape(re.sub(r"<[^>]+>", " ", html))
    permises = _technos(" ".join([profil, visible, *(p.description for p in catalogue)]))
    liste = "\n".join(f"- {p.nom} : {p.description}" for p in projets)
    utilisateur = (
        f"Poste : {_nettoyer(cible.poste) if cible.poste else 'candidature spontanée'}\n"
        f"Entreprise : {_nettoyer(cible.entreprise or 'non précisée')}\n"
        f"Disponibilité : {_DISPONIBILITE.get(piste, _DISPONIBILITE[Piste.ALTERNANCE])}\n"
        f"Projets mis en avant dans le CV :\n{liste}\n"
    )
    accroche: str | None = _ACCROCHE_STAGE
    if piste != Piste.STAGE:
        utilisateur += f"\nOffre ou activité :\n{_nettoyer(texte_cible)[:MAX_DESCRIPTION]}"
        accroche = _accroche(llm, http, _SYSTEME.format(profil=profil), utilisateur, permises)
    noms = (blocs[normaliser_texte(projets[0].nom)], blocs[normaliser_texte(projets[1].nom)])
    return CvGenere(
        html=remplir(html, accroche=accroche, recherche=recherche, projets=noms),
        projets=(projets[0].nom, projets[1].nom),
        accroche_repli=accroche is None,
    )
