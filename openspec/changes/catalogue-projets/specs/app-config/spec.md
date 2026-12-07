# Spec Delta

## ADDED Requirements

### Requirement: Project catalogue
Le fichier local de liens SHALL accepter, pour chaque ligne `projet <nom>: <url>`, une description facultative après ` | `. Le nom, l'URL et la description SHALL être lus sans perte ; une ligne sans description SHALL rester valide. Le fichier SHALL rester hors git.

#### Scenario: Line with description
- **WHEN** la ligne est `projet VibeDiff: https://exemple.test/vibediff | Rust, diff sémantique, 120 tests`
- **THEN** le projet a le nom « VibeDiff », cette URL et cette description

#### Scenario: Legacy line
- **WHEN** la ligne est `projet JO Paris: https://exemple.test/jo`
- **THEN** le projet a le nom « JO Paris », cette URL et aucune description
