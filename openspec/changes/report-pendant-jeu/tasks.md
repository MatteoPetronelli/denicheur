# Tasks

## Lot 1 — Détection et configuration

Skills : tdd-workflow. Premier pas bloquant : tests rouges de `jeu_en_cours`.

- [ ] 1.1 `tests/test_jeux.py` : sortie CSV simulée de `tasklist` → nom trouvé (casse différente comprise), aucun jeu → `None`, liste vide → `None` sans appel, `lister` qui lève `OSError` → `None`. Vérifier qu'ils échouent.
- [ ] 1.2 Créer `src/denicheur/jeux.py` ; vérifier que 1.1 passe et qu'une mutation (retrait de `casefold`) fait échouer un test.
- [ ] 1.3 `config.py` : champ `jeux: list[str]` (défaut vide, chaînes non vides) ; `config/recherches.yaml` avec la liste livrée et le commentaire sur `javaw.exe` ; tests dans `tests/test_config.py` (défaut, absence, chaîne vide refusée).

## Lot 2 — Branchement dans `run`

Skills : tdd-workflow. Premier pas bloquant : test rouge dans `tests/test_run.py`.

- [ ] 2.1 Test : `_run` avec `jeu_en_cours` patché sur un nom → aucune source appelée, `ollama_actif` jamais entré, sortie « Run reporté : … », code 0 ; sans jeu → comportement inchangé.
- [ ] 2.2 Appel dans `_run` après `load_config` ; vérifier au vert.
- [ ] 2.3 README : une ligne dans la section tâche planifiée (report pendant un jeu, clé `jeux`).

## Lot 3 — Vérification

- [ ] 3.1 Réel : lancer un jeu de la liste, `py -m denicheur run --mode auto --dry-run` → « Run reporté » et aucun processus Ollama ; jeu fermé → run normal.
- [ ] 3.2 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
