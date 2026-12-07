# Proposal

## Why

Le digest propose parfois comme nouvelles des offres déjà expirées (« Malheureusement, cette offre n'est plus disponible » chez Adzuna, « Cette offre a expiré sur Indeed »). L'utilisateur ne le découvre qu'en ouvrant le lien, et rien n'empêche l'offre de rester dans le kanban.

Les pages Indeed (`viewjob` → 401) et Adzuna (`details` → 403) refusent les requêtes automatiques ; on ne contourne pas ces protections. Un seuil d'âge plus court a été écarté : une offre récente peut déjà être expirée.

## What Changes

- **Bouton « ⌛ Expirée »** sur chaque offre du digest et des alertes (action `o`). Il pose le motif `lien_expire` sur l'offre ; une offre sans suivi ou `interessante` passe `ignoree` (elle quitte la colonne « Nouvelles » du kanban). Une candidature déjà envoyée garde son statut. Le clavier devient « ⌛ Marquée expirée ».
- **Vérification à la collecte** des nouvelles offres retenues, hors Indeed et Adzuna : une requête GET (redirections suivies, délai court, nombre plafonné par run). Motif `lien_expire` si la réponse finale est 404 ou 410, ou si la page contient un texte d'expiration connu. Tout autre cas (401, 403, captcha, délai dépassé, erreur réseau, page non HTML) garde l'offre.
- L'offre marquée ne revient pas : la déduplication par URL et par clé entreprise|titre|commune couvre déjà les offres rejetées.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `offer-filtering`: règle `lien_expire` à la collecte.
- `telegram-bot`: bouton « ⌛ Expirée ».

## Impact

- Nouveau module `src/denicheur/pipeline/liens.py` ; branchement dans `_collecter_sources` (`pipeline/run.py`) ; `telegram/keyboard.py` (`o` ajouté à `_DONNEE`), `telegram/bot.py`, `messages_fr.py`, `db/repo.py` (`marquer_expiree`).
- Tests : `tests/test_liens.py` (`httpx.MockTransport`), `tests/test_pipeline.py`, `tests/test_bot.py`, `tests/test_keyboard.py`.
- Aucune dépendance, aucune migration (`motif_rejet` existe). Le dashboard n'a pas à changer : l'offre passe `ignoree` ou reste suivie.
