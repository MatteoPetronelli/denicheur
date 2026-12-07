# Design

## Context

`_livrer` (`telegram/bot.py`) envoie, pour une lettre, le texte relu, le PDF, le DOCX, puis `accompagnement_telegram` avec `clavier_brouillon(brouillon_id)` ; pour un brouillon d'e-mail, un seul message `texte_brouillon` avec ce même clavier. `_deposer` remplace ensuite le clavier par `clavier_depose()`. Le bouton `p` (offre) et `e` (entreprise) existent déjà et remplacent le clavier du message appuyé par `clavier_envoyee()`. `message_accompagnement` sert aussi de corps Gmail : on ne le touche pas.

## Goals / Non-Goals

**Goals:** rappeler au bon endroit et rendre le clic possible là où l'utilisateur lit.

**Non-Goals:** rappel planifié, détection automatique d'envoi, changement du digest.

## Decisions

- **Ligne de rappel dans Telegram uniquement.** Une fonction `rappel_suivi(entreprise: bool) -> str` dans `messages_fr.py`, ajoutée par `_livrer` au message qui porte le clavier (après `accompagnement_telegram` ou `texte_brouillon`), en respectant `LIMITE_TELEGRAM` (le texte du brouillon est tronqué avant, le rappel jamais). Alternative écartée : modifier `message_accompagnement`, qui finirait dans Gmail.
- **Claviers combinés.** `clavier_brouillon(brouillon_id, suivi: str | None)` où `suivi` vaut `"p:<offre_id>"`, `"e:<entreprise_id>"` ou `None` (relance) ; même chose pour `clavier_depose(suivi)`. `_livrer` connaît la cible ; `_deposer` la retrouve par `brouillon.offre_id` / `brouillon.entreprise_id` et le type (`relance` → pas de suivi). Les données restent conformes à `_DONNEE`, aucune nouvelle action.
- **Le bouton de suivi réutilise `_bouton`.** Aucun nouveau chemin : `p` et `e` gardent leurs garde-fous (déjà fait, transition refusée). Leur `edit_keyboard` remplace tout le clavier du message par « ✅ Envoyée » : acceptable, le brouillon Gmail n'a plus d'intérêt une fois la candidature envoyée.

## Risks / Trade-offs

- [Un appui « Je postule » sur le message de rappel retire le bouton Gmail non encore utilisé] → c'est l'ordre attendu (Gmail, envoi, puis suivi) ; le brouillon reste consultable dans le dashboard.
- [Messages déjà envoyés avant le déploiement] → ils gardent l'ancien clavier ; `g:` reste compris.
