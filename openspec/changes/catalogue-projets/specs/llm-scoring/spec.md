# Spec Delta

## ADDED Requirements

### Requirement: Project picked from the catalogue
Le prompt de notation SHALL présenter tous les projets du catalogue par leur nom et leur description, sans URL, et SHALL demander dans `projet_a_citer` le nom exact d'un de ces projets. Un catalogue absent SHALL laisser le prompt sans liste de projets, sans erreur.

#### Scenario: Catalogue in the prompt
- **WHEN** le catalogue contient neuf projets
- **THEN** le prompt système cite les neuf noms et leurs descriptions, et aucune URL

#### Scenario: Stable prompt
- **WHEN** deux offres sont notées dans le même run
- **THEN** le prompt système est identique pour les deux
