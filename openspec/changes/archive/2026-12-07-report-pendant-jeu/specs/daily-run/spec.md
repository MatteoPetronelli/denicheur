# Spec Delta

## ADDED Requirements

### Requirement: Postpone while a game runs
Au début de chaque `run`, y compris `--dry-run`, le système SHALL vérifier si un processus dont le nom figure dans `jeux` est en cours d'exécution, sans tenir compte de la casse. Si c'est le cas, le run SHALL s'arrêter avant toute collecte, notation, démarrage d'Ollama et envoi Telegram, SHALL écrire une ligne indiquant le report et le processus trouvé, et SHALL sortir avec le code 0. Le run suivant SHALL rattraper le travail dû comme après un run manqué.

#### Scenario: Game running
- **WHEN** `run` démarre alors que `FortniteClient-Win64-Shipping.exe` tourne
- **THEN** aucune source n'est appelée, Ollama n'est pas démarré, aucun message n'est envoyé, la sortie indique « Run reporté » avec ce nom et le code de sortie est 0

#### Scenario: Case-insensitive match
- **WHEN** la liste contient `Overwatch.exe` et que le processus s'appelle `overwatch.exe`
- **THEN** le run est reporté

#### Scenario: No game
- **WHEN** aucun processus listé ne tourne
- **THEN** le run se déroule normalement

#### Scenario: Catch-up after postponement
- **WHEN** le run de l'heure du digest a été reporté et que le run suivant démarre sans jeu
- **THEN** la collecte due et le digest du jour sont faits par ce run

#### Scenario: Process list unavailable
- **WHEN** la liste des processus ne peut pas être lue
- **THEN** le run se déroule normalement
