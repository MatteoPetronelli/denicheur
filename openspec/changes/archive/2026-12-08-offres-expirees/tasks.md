# Tasks

## Lot 1 — Bouton « ⌛ Expirée »

Skills : tdd-workflow. Premier pas bloquant : test rouge de `marquer_expiree`.

- [x] 1.1 `tests/test_tracking.py` : `marquer_expiree` sur offre sans suivi ou `interessante` → motif + `ignoree` ; sur `candidature_envoyee` → motif, statut inchangé ; second appel → faux, base inchangée ; offre inconnue → erreur ; offre marquée absente de `offres_a_notifier` et URL/clé toujours connues. Puis `db/repo.py` jusqu'au vert.
- [x] 1.2 `keyboard.py` : action `o` dans `_DONNEE`, bouton dans `clavier_offre`, `clavier_expiree()` inerte ; tests `tests/test_keyboard.py`.
- [x] 1.3 `bot.py` + `messages_fr.py` (`CB_EXPIREE`, `CB_DEJA_EXPIREE`) ; tests `tests/test_bot.py` (appui, double appui, offre inconnue, réponse et clavier).

## Lot 2 — Vérification

- [x] 2.1 Réel : redémarrer le bot, appuyer sur « ⌛ Expirée » sur une offre expirée et la voir dans « écartées » du dashboard.
- [x] 2.2 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
