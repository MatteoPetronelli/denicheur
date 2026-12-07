# Spec Delta

## ADDED Requirements

### Requirement: Project resolved against the catalogue
Avant chaque lettre ou brouillon, le projet à citer SHALL être résolu contre le catalogue : un nom proposé qui correspond à un projet, sans tenir compte de la casse ni des accents, désigne ce projet ; sinon, le projet retenu SHALL être celui dont la description partage le plus de mots significatifs avec l'offre (ou l'activité de l'entreprise), à égalité le premier du catalogue. Le message au rédacteur SHALL donner le nom exact et la description du projet retenu, avec la consigne de le citer par ce nom, et SHALL NOT contenir d'URL. Sans catalogue, le comportement actuel SHALL être conservé.

#### Scenario: Valid proposal
- **WHEN** la notation propose « vibediff » et que le catalogue contient « VibeDiff »
- **THEN** le rédacteur reçoit « VibeDiff » et sa description

#### Scenario: Unknown proposal
- **WHEN** la notation propose « web app JO Paris 2024 » et que le catalogue ne contient que « JO Paris » et « NanoDrop »
- **THEN** le projet retenu est celui dont la description recoupe le plus l'offre

#### Scenario: Different offers, different projects
- **WHEN** une offre Rust et une offre React sont rédigées avec un catalogue décrivant un projet Rust et un projet React
- **THEN** chaque lettre reçoit le projet correspondant à sa technologie

#### Scenario: Link follows the cited name
- **WHEN** la lettre cite « Nanodrop » et que le catalogue contient « NanoDrop »
- **THEN** le lien de NanoDrop figure sous la signature
