# Tasks

## Lot 1 — Catalogue

Skills : tdd-workflow, prompt-engineering. Premier pas bloquant : tests rouges de `lire_liens`.

- [x] 1.1 `tests/test_documents.py` : ligne avec ` | description`, ligne sans, nom avec casse conservée, URL contenant `|` absente (la description suit le premier ` | ` après l'URL). Puis `lire_liens` → `Projet(nom, url, description)` jusqu'au vert.
- [x] 1.2 `_lignes_liens` : comparaison sans casse ni accents ; test « Nanodrop » ↔ « NanoDrop » et « recettes » ↔ « Recettes » ; le scénario existant « projet non cité sans lien » reste vert.

## Lot 2 — Choix du projet (en code)

Skills : tdd-workflow, mutation-verified-testing. Premier pas bloquant : tests rouges de `choisir_projet`.

- [x] 2.1 `tests/test_projets.py` : technologies différentes → projets différents, prose et mots génériques ignorés, termes courts, égalité stable et variée, catalogue vide → `None` ; puis `redaction/projets.py`.
- [x] 2.2 Mutation : retirer le repli par recoupement → un test échoue.

## Lot 3 — Prompts

Skills : prompt-engineering. Premier pas bloquant : test rouge du prompt de notation.

- [x] 3.1 Le projet enregistré avec le score est choisi par le code (`scoring/service.py`) ; le prompt de notation ne le demande plus ; pas de ligne Telegram sans projet.
- [x] 3.2 `redaction/prompts.py` + `service.py` : nom et description du projet retenu, « désigne-le par ce nom », pour offre et entreprise ; aucune URL dans les messages.

## Lot 4 — Vérification

- [x] 4.1 L'utilisateur complète les descriptions dans `profile/liens.md` et retire la ligne « Projets » de `profile/profil.md` ; README : format du catalogue.
- [x] 4.2 Réel : trois lettres pour trois offres de technologies différentes (dont une Rust ou IA) → au moins deux projets différents cités, avec le bon lien sous la signature.
- [x] 4.3 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
