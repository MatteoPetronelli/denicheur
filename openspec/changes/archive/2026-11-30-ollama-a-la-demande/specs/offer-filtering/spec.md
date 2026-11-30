# Spec Delta

## ADDED Requirements

### Requirement: Broad technical title keywords
Les mots-clés du titre SHALL couvrir les langages, métiers et domaines techniques courants, de sorte qu'un titre informatique sans « développeur » ni « web » ne soit pas rejeté pour `mots_cles_absents`.

#### Scenario: Language in title
- **WHEN** le titre est « Alternance Développeur Rust », « Ingénieur C++ » ou « Alternant DevOps »
- **THEN** l'offre n'a pas le motif `mots_cles_absents`

#### Scenario: Non-technical title still rejected
- **WHEN** le titre est « Comptable »
- **THEN** le motif est `mots_cles_absents`
