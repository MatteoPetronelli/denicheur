# Proposal

## Why

Les lettres citent presque toujours la web app JO Paris 2024 ou l'assistant boursier. Le modèle choisit le projet dans la ligne « Projets » de `profile/profil.md`, qui n'en connaît que quatre (ces deux-là en tête), alors que `profile/liens.md` en liste neuf. Le modèle ne voit jamais `liens.md`, et ne sait rien des autres projets (stack, ce qu'ils montrent), donc il ne peut ni les choisir ni en parler.

## What Changes

- `profile/liens.md` devient le catalogue des projets : chaque ligne `projet <nom>: <url>` accepte une description facultative après ` | ` (stack, ce que le projet montre, une ligne). Format actuel toujours lu.
- Le prompt de notation liste les projets du catalogue (nom et description, **jamais l'URL**) à la place de la ligne « Projets » du profil, et demande le nom exact dans `projet_a_citer`.
- À la rédaction, le projet est résolu contre le catalogue : nom proposé reconnu (sans tenir compte de la casse ni des accents) → ce projet ; sinon, projet dont la description recoupe le plus de mots de l'offre (ou de l'activité de l'entreprise). La rédaction reçoit le nom exact et la description du projet, et la consigne de le citer par ce nom.
- Le lien sous la signature reste celui des projets cités dans le texte, mais la comparaison ignore désormais casse et accents.
- La ligne « Projets » de `profil.md` est retirée par l'utilisateur (le catalogue la remplace) ; le change livre une note dans le README.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `llm-scoring`: projet choisi dans le catalogue.
- `draft-writing`: projet résolu contre le catalogue et décrit au rédacteur.
- `app-config`: format du catalogue de projets.

## Impact

- `src/denicheur/redaction/documents.py` (`lire_liens`, `_lignes_liens`), `src/denicheur/scoring/prompts.py`, `src/denicheur/redaction/prompts.py`, `src/denicheur/redaction/service.py`, nouvelle fonction `choisir_projet` (module `redaction/projets.py`).
- `profile/liens.md` et `profile/profil.md` : fichiers locaux, édités par l'utilisateur (descriptions).
- Tests : `tests/test_documents.py`, `tests/test_scoring.py`, `tests/test_redaction.py`, `tests/test_redaction_entreprise.py`, nouveau `tests/test_projets.py`.
- Les scores déjà en cache gardent leur ancien `projet_a_citer` ; la résolution à la rédaction les rattrape.
