# Tasks

## 1. Lot 1 : sujet du mail et filtre de diplôme (skills : tdd-workflow, mutation-verified-testing, clean-code)

- [x] 1.1 Étape bloquante : lancer `py -m pytest -q` et noter que la base est verte avant de toucher au code.
- [x] 1.2 `OffreMail.sujet` et `analyser` : lire `msg["Subject"]` pour Jobtome et LinkedIn, vide pour Indeed. Tests dans `tests/test_parsers.py` sur `jobtome_2.eml` (sujet avec requête) et `indeed_1.eml` (sujet vide). Vérifié : tests verts ; mutation : remplir le sujet pour Indeed → rouge.
- [x] 1.3 `email_alertes._offre` : `piste_dans(titre) or piste_dans(sujet) or AUTRE`. Tests dans `tests/test_email_source.py` : les quatre scénarios de `email-alert-source` (sujet utile, titre prioritaire, Indeed ignoré, rien). Vérifié : tests verts ; mutation : inverser la priorité titre/sujet → rouge.
- [x] 1.4 `src/denicheur/pipeline/diplome.py` : `diplome_trop_eleve(texte) -> bool`. Tests paramétrés : « Bac+5 », « Bac +4 », « bac + 5 », « Master 2 », « M2 » → vrai ; « Bac+3 à Bac+5 », « Bac +3/+5 », « Licence ou Master 1 », « Scrum Master », texte vide → faux. Vérifié : tests verts ; mutation : retirer la garde « niveau bas » → rouge.
- [x] 1.5 `prefilter._motif` : règle `diplome_trop_eleve` entre `mots_cles_absents` et `teletravail`, sur titre et description. Tests dans `tests/test_pipeline.py` : motif posé, offre mixte conservée, ordre des motifs (un mot exclu l'emporte). La fixture existante garde exactement ITIC et Woodoo retenues. Vérifié : tests verts ; mutation : placer la règle avant `piste_autre` → rouge.
- [x] 1.6 Gate complète : `py -m ruff format --check .`, `py -m ruff check .`, `py -m mypy src`, `py -m pytest -q`, `openspec validate filtre-diplome-et-sujet-mail --strict`, `graphify update .`.

## Workflow follow-up

- Archiver le change, puis `openspec validate --specs --strict`.
- Mettre à jour `CLAUDE.md` (statut et motif `diplome_trop_eleve`).
