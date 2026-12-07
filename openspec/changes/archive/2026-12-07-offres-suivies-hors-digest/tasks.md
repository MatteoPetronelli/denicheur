# Tasks

## Lot 1 — Exclusion des offres suivies

Skills : tdd-workflow. Premier pas bloquant : test rouge du digest.

- [x] 1.1 `tests/test_telegram.py` : offre ignorée, gardée ou postulée avant envoi → absente du digest ; vérifier que le test échoue.
- [x] 1.2 `offres_a_notifier` : exclure les offres présentes dans `candidatures` ; vérifier au vert.
- [x] 1.3 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
