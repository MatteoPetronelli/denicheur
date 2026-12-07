# Tasks

## Lot 1 — Catalogue

Skills : tdd-workflow, prompt-engineering. Premier pas bloquant : tests rouges de `lire_liens`.

- [ ] 1.1 `tests/test_documents.py` : ligne avec ` | description`, ligne sans, nom avec casse conservée, URL contenant `|` absente (la description suit le premier ` | ` après l'URL). Puis `lire_liens` → `Projet(nom, url, description)` jusqu'au vert.
- [ ] 1.2 `_lignes_liens` : comparaison sans casse ni accents ; test « Nanodrop » ↔ « NanoDrop » et « recettes » ↔ « Recettes » ; le scénario existant « projet non cité sans lien » reste vert.

## Lot 2 — Choix du projet

Skills : tdd-workflow, mutation-verified-testing. Premier pas bloquant : tests rouges de `choisir_projet`.

- [ ] 2.1 `tests/test_projets.py` : proposition valide (casse/accents différents), proposition inconnue → recoupement avec la description, égalité → premier du catalogue, catalogue vide → `None`, offre Rust vs offre React → projets différents. Vérifier qu'ils échouent, puis `redaction/projets.py`.
- [ ] 2.2 Mutation : retirer le repli par recoupement → un test échoue.

## Lot 3 — Prompts

Skills : prompt-engineering. Premier pas bloquant : test rouge du prompt de notation.

- [ ] 3.1 `scoring/prompts.py` : section « Projets » construite depuis le catalogue (nom : description), consigne « nom exact » ; test : neuf noms présents, aucune `http` dans le prompt, prompt identique entre deux appels.
- [ ] 3.2 `redaction/prompts.py` + `service.py` : message utilisateur avec « Projet à citer : <nom> — <description> » et « cite-le par ce nom » pour offre et entreprise ; tests dans `tests/test_redaction.py` et `tests/test_redaction_entreprise.py` (aucune URL dans les messages).

## Lot 4 — Vérification

- [ ] 4.1 L'utilisateur complète les descriptions dans `profile/liens.md` et retire la ligne « Projets » de `profile/profil.md` ; README : format du catalogue.
- [ ] 4.2 Réel : trois lettres pour trois offres de technologies différentes (dont une Rust ou IA) → au moins deux projets différents cités, avec le bon lien sous la signature.
- [ ] 4.3 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
