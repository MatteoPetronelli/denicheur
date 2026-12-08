# Spec Delta

## ADDED Requirements

### Requirement: Project chosen by code
Le `projet_a_citer` enregistré avec un score SHALL être choisi par le programme dans le catalogue, selon la règle de rédaction, et SHALL NOT dépendre de la réponse du modèle. Sans catalogue, la réponse du modèle SHALL être conservée. Le prompt de notation SHALL NOT contenir d'URL de projet.

#### Scenario: Model answer replaced
- **WHEN** le catalogue contient un projet Java et un projet Rust et que l'offre est un poste Java
- **THEN** le score enregistré nomme le projet Java, quelle que soit la réponse du modèle

#### Scenario: Empty project not shown
- **WHEN** un score n'a aucun projet
- **THEN** le message Telegram de l'offre n'affiche pas de ligne « Projet à citer »
