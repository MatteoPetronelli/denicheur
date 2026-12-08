# Proposal

## Why

Le digest propose parfois comme nouvelles des offres déjà expirées (« Malheureusement, cette offre n'est plus disponible » chez Adzuna, « Cette offre a expiré sur Indeed »). L'utilisateur ne le découvre qu'en ouvrant le lien, et rien ne lui permet de le signaler : l'offre reste dans le kanban.

## What Changes

- **Bouton « ⌛ Expirée »** sur chaque offre du digest, des alertes et des commandes (action `o`). Il pose le motif `lien_expire` sur l'offre ; une offre sans suivi ou `interessante` passe `ignoree` (elle quitte la colonne « Nouvelles » du kanban). Une candidature déjà envoyée garde son statut. Le clavier devient « ⌛ Marquée expirée ».
- L'offre marquée ne revient pas : la déduplication par URL et par clé entreprise|titre|commune couvre déjà les offres rejetées.
- **Vérification automatique des liens : abandonnée** (décision du 2026-12-07). Sur 357 offres retenues, 349 venaient d'Indeed et d'Adzuna, dont les pages refusent les requêtes automatiques ; LinkedIn répondait tantôt 429 tantôt 404 à la même page. Il restait 5 offres vérifiables.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `telegram-bot`: bouton « ⌛ Expirée ».
- `telegram-digest`: le clavier d'une offre compte six boutons (la spec en annonçait encore quatre).

## Impact

- `telegram/keyboard.py` (`o` ajouté à `_DONNEE`), `telegram/bot.py`, `messages_fr.py`, `db/repo.py` (`marquer_expiree`).
- Tests : `tests/test_tracking.py`, `tests/test_bot.py`, `tests/test_keyboard.py`.
- Aucune dépendance, aucune migration (`motif_rejet` existe). Le dashboard n'a pas à changer : l'offre passe `ignoree` ou reste suivie.
