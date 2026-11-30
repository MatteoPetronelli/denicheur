# Tasks

## Lot 1 — Ollama à la demande

Skills : tdd-workflow, mutation-verified-testing. Premier pas bloquant : test rouge de `ollama_actif`.

- [x] 1.1 Écrire `tests/test_ollama_local.py` (monkeypatch `httpx.get`, `subprocess.Popen`, `subprocess.run`, `shutil.which`) : déjà prêt → ni Popen ni taskkill ; pas prêt → Popen `serve` puis `taskkill /T /F` même si le bloc lève ; exe introuvable → aucun lancement, pas d'erreur. Vérifier qu'ils échouent.
- [x] 1.2 Créer `src/denicheur/ollama_local.py` (`ollama_actif(url)`) ; vérifier que les tests 1.1 passent et qu'une mutation (retrait de `/T` ou du `finally`) les fait échouer.
- [x] 1.3 Entourer `executer(...)` dans `_run` (`src/denicheur/__main__.py`) par `with ollama_actif(config.llm.url)` ; vérifier `py -m pytest -q`.
- [x] 1.4 Entourer l'appel au rédacteur dans `_generer` (`src/denicheur/telegram/bot.py`) ; adapter les tests du bot si besoin (patch de `ollama_actif`) ; vérifier `py -m pytest -q`.
- [x] 1.5 README : ligne « désactiver le démarrage automatique d'Ollama » dans la section Ollama ; vérifier à la relecture.

## Lot 2 — Mots-clés du titre

Skills : tdd-workflow. Premier pas bloquant : test paramétré rouge.

- [x] 2.1 Ajouter dans `tests/test_pipeline.py` des cas : « Alternance Développeur Rust », « Ingénieur C++ », « Alternant DevOps », « Développeur C# .NET » sans motif `mots_cles_absents` ; « Comptable » garde `mots_cles_absents`. Vérifier qu'ils échouent.
- [x] 2.2 Élargir `mots_cles_titre` dans `config/recherches.yaml` ; vérifier que 2.1 passe et que la fixture garde exactement ITIC et Woodoo retenues (sinon ajuster le test fixture en connaissance de cause).

## Lot 3 — Vérification

- [ ] 3.1 Réel : Ollama arrêté, `py -m denicheur run --mode auto --dry-run` → processus `ollama` visible pendant la notation, `Get-Process ollama*` vide après.
- [x] 3.2 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
