# Design

## Context

`_run` (`__main__.py`) migre la base, charge la config, construit les sources puis exécute `executer` dans `ollama_actif`. La tâche `Denicheur` tourne toutes les heures (`MultipleInstances IgnoreNew`) ; `_alternance_due`, `_stage_due` et le digest se basent sur des horodatages stockés, donc un run qui ne fait rien est rattrapé au suivant.

## Goals / Non-Goals

**Goals:** ne rien lancer de lourd pendant une partie ; rester sans dépendance.

**Non-Goals:** reporter le bot ; reprendre automatiquement à la fin du jeu (le run horaire suffit) ; détection par usage GPU.

## Decisions

- **`tasklist /FO CSV /NH`** via `subprocess.run(..., capture_output=True, text=True, creationflags=CREATE_NO_WINDOW)`, première colonne lue avec `csv`. Alternative écartée : `psutil`, dépendance pour une ligne.
- **`jeu_en_cours(noms, lister=_tasklist) -> str | None`** : `lister` injectable pour les tests ; comparaison par `casefold()` ; une erreur de `tasklist` (absent, code ≠ 0, `OSError`) renvoie `None` (on ne bloque jamais la collecte sur un échec de détection).
- **Placement** : juste après `load_config`, avant la construction des clients et `ollama_actif`. La migration reste avant (rapide, idempotente) ; aucun horodatage d'exécution n'est écrit.
- **`javaw.exe`** couvre Minecraft Java mais aussi toute application Java ; commentaire dans le YAML pour que l'utilisateur le retire au besoin.
- **Code 0** : la tâche planifiée ne doit pas signaler d'échec.

## Risks / Trade-offs

- [Joueur à l'heure du digest tous les soirs] → digest retardé jusqu'au premier run sans jeu ; accepté par l'utilisateur.
- [Nom de processus qui change après une mise à jour du jeu] → liste dans la config, modifiable sans code.
