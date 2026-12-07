# Proposal

## Why

La tâche planifiée lance `run` toutes les heures ; la notation démarre Ollama, qui occupe le GPU et la RAM. Pendant une partie (Fortnite, League of Legends, Valorant, Overwatch, Minecraft), cela fait chuter les performances du jeu.

## What Changes

- Au début de `run` (y compris `--dry-run`), le système regarde si un processus de jeu listé dans la configuration tourne. Si oui, le run s'arrête aussitôt, sans collecte, notation, envoi ni démarrage d'Ollama, écrit « Run reporté : <processus> en cours » et sort avec le code 0.
- Le run horaire suivant rattrape le travail grâce aux horodatages existants (collecte alternance due, stage une fois par jour, digest du jour).
- Nouvelle clé `jeux` dans `config/recherches.yaml` : liste de noms de processus, comparés sans tenir compte de la casse. Valeur livrée : `FortniteClient-Win64-Shipping.exe`, `League of Legends.exe`, `VALORANT-Win64-Shipping.exe`, `Overwatch.exe`, `Minecraft.Windows.exe`, `javaw.exe`. Liste vide : la vérification est désactivée.
- Le bot n'est pas concerné.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `daily-run`: report du run quand un jeu tourne.
- `app-config`: clé `jeux`.

## Impact

- Nouveau module `src/denicheur/jeux.py` (`jeu_en_cours`), appel dans `_run` (`src/denicheur/__main__.py`), modèle `Config` (`src/denicheur/config.py`), `config/recherches.yaml`, README (section tâche planifiée).
- Tests : `tests/test_jeux.py`, `tests/test_config.py`, `tests/test_run.py`.
- Aucune dépendance : `tasklist` via `subprocess`, Windows uniquement comme le reste du projet.
