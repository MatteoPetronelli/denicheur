# Spec Delta

## ADDED Requirements

### Requirement: Game process list
La configuration SHALL accepter une clé `jeux`, liste de noms de processus (chaînes non vides). Une clé absente ou une liste vide SHALL désactiver la vérification.

#### Scenario: Default list
- **WHEN** la configuration livrée est chargée
- **THEN** `jeux` contient les processus de Fortnite, League of Legends, Valorant, Overwatch et Minecraft

#### Scenario: Missing key
- **WHEN** `jeux` est absent
- **THEN** la configuration se charge et aucun run n'est reporté

#### Scenario: Invalid entry
- **WHEN** `jeux` contient une chaîne vide
- **THEN** le chargement échoue avec un message qui nomme la clé
