# Proposal

## Why

Les lettres citent presque toujours la web app JO Paris 2024 ou l'assistant boursier. Le modèle choisissait le projet dans la ligne « Projets » de `profile/profil.md`, qui n'en connaissait que quatre (ces deux-là en tête), alors que `profile/liens.md` en liste davantage et que le modèle ne le voyait jamais.

Essai du 2026-12-08 : même avec le catalogue complet sous les yeux, `llama3.1:8b` proposait « assistant boursier » pour 5 offres sur 7. Le choix passe donc au code.

## What Changes

- `profile/liens.md` devient le catalogue des projets : `projet <nom>: <url> | <technologies> ; <ce que ça montre>`. Format sans description toujours lu ; une URL vide (dépôt privé) laisse le projet citable sans lien.
- **Le code choisit le projet** : celui dont les technologies (avant le « ; ») recoupent le plus l'offre ou l'activité de l'entreprise ; à égalité, le choix dépend de la cible (stable pour elle, varié d'une cible à l'autre).
- Le projet retenu est enregistré avec le score (ligne « Projet à citer » de Telegram) et donné au rédacteur avec sa description et la consigne de le citer par son nom.
- Le prompt de notation ne demande plus de projet au modèle.
- Le lien sous la signature suit les noms cités, sans tenir compte de la casse ni des accents.
- La ligne « Projets » de `profil.md` est retirée.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `llm-scoring`: le projet enregistré est choisi par le code.
- `draft-writing`: projet choisi dans le catalogue et décrit au rédacteur.
- `app-config`: format du catalogue de projets.

## Impact

- Nouveau module `src/denicheur/redaction/projets.py` ; `redaction/documents.py`, `redaction/prompts.py`, `redaction/service.py`, `scoring/prompts.py`, `scoring/service.py`, `messages_fr.py`.
- `profile/liens.md` (local) et `profile/profil.md` (versionné).
- Les scores déjà en cache gardent leur ancien `projet_a_citer` à l'affichage ; la rédaction recalcule le choix.
