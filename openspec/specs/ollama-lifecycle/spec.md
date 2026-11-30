# ollama-lifecycle Specification

## Purpose
Garder Ollama arrêté hors usage pour libérer la RAM : il est démarré juste avant les appels LLM et arrêté juste après.

## Requirements

### Requirement: On-demand start
Avant les appels LLM d'une collecte (`run`, y compris `--dry-run`) ou d'une rédaction de brouillon dans le bot, le système SHALL vérifier qu'Ollama répond à l'URL configurée et, sinon, SHALL le démarrer sans fenêtre visible et attendre qu'il réponde, 30 secondes au plus.

#### Scenario: Ollama stopped before a run
- **WHEN** `run` démarre et qu'Ollama ne répond pas
- **THEN** Ollama est lancé et la notation l'utilise

#### Scenario: Ollama stopped before a draft
- **WHEN** l'utilisateur demande un brouillon dans le bot et qu'Ollama ne répond pas
- **THEN** Ollama est lancé avant la rédaction

### Requirement: Stop after use
Un Ollama démarré par le système SHALL être arrêté, avec tous ses sous-processus, dès la fin de la collecte ou de la rédaction, que celle-ci réussisse ou échoue.

#### Scenario: Run finished
- **WHEN** une collecte a lancé Ollama et se termine, même en échec
- **THEN** plus aucun processus Ollama lancé par elle ne tourne

### Requirement: Existing instance left alone
Un Ollama qui répond déjà au début SHALL être utilisé tel quel et SHALL NOT être arrêté.

#### Scenario: Already running
- **WHEN** Ollama répond déjà au début d'une collecte
- **THEN** aucun processus n'est lancé ni arrêté

### Requirement: Missing or slow Ollama
Si l'exécutable Ollama est introuvable ou ne répond pas dans le délai, le système SHALL poursuivre sans erreur supplémentaire ; les appels LLM échouent alors comme « Ollama indisponible ».

#### Scenario: Executable not found
- **WHEN** Ollama ne répond pas et que son exécutable est introuvable
- **THEN** la collecte continue avec la notation dégradée habituelle
