"""Clavier en ligne des offres et lecture stricte de la donnée d'un bouton (≤ 64 octets)."""

import re
from typing import Any

# p b r x d l o : offre ; s t e i : entreprise ; g : brouillon
_DONNEE = re.compile(r"[pbrxgldstieo]:[0-9]{1,9}")


def clavier_offre(offre_id: int) -> dict[str, Any]:
    def bouton(texte: str, action: str) -> dict[str, str]:
        return {"text": texte, "callback_data": f"{action}:{offre_id}"}

    return {
        "inline_keyboard": [
            [bouton("✅ Je postule", "p"), bouton("✍️ Brouillon", "b")],
            [bouton("⏰ Rappel", "r"), bouton("🚫 Ignorer", "x")],
            [bouton("📄 Lettre + CV", "d"), bouton("⌛ Expirée", "o")],
        ]
    }


def clavier_entreprise(entreprise_id: int) -> dict[str, Any]:
    def bouton(texte: str, action: str) -> dict[str, str]:
        return {"text": texte, "callback_data": f"{action}:{entreprise_id}"}

    return {
        "inline_keyboard": [
            [bouton("✉️ Brouillon spontané", "s"), bouton("📄 Lettre + CV", "t")],
            [bouton("✅ Envoyée", "e"), bouton("❌ Ignorer", "i")],
        ]
    }


def _un_bouton(texte: str, donnee: str) -> dict[str, Any]:
    return {"inline_keyboard": [[{"text": texte, "callback_data": donnee}]]}


def _avec_suivi(clavier: dict[str, Any], suivi: str | None) -> dict[str, Any]:
    """Ajoute le bouton de suivi : `suivi` vaut `p:<offre>`, `e:<entreprise>` ou None (relance)."""
    if suivi is not None:
        libelle = "✅ Je postule" if suivi.startswith("p:") else "✅ Envoyée"
        clavier["inline_keyboard"].append([{"text": libelle, "callback_data": suivi}])
    return clavier


def clavier_brouillon(brouillon_id: int, suivi: str | None = None) -> dict[str, Any]:
    return _avec_suivi(_un_bouton("📥 Créer le brouillon Gmail", f"g:{brouillon_id}"), suivi)


def clavier_depose(suivi: str | None = None) -> dict[str, Any]:
    return _avec_suivi(_un_bouton("✅ Brouillon Gmail créé", "noop"), suivi)


def clavier_rappel(offre_id: int) -> dict[str, Any]:
    return _un_bouton("✉️ Relance", f"l:{offre_id}")


def clavier_envoyee() -> dict[str, Any]:
    return {"inline_keyboard": [[{"text": "✅ Envoyée", "callback_data": "noop"}]]}


def clavier_expiree() -> dict[str, Any]:
    return _un_bouton("⌛ Marquée expirée", "noop")


def lire_donnee(donnee: object) -> tuple[str, int] | None:
    """(action, offre_id), ou None si la donnée n'a pas exactement la forme attendue."""
    if not isinstance(donnee, str) or not _DONNEE.fullmatch(donnee):
        return None
    action, _, ident = donnee.partition(":")
    return action, int(ident)
