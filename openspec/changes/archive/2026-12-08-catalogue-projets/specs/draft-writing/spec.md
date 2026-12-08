# Spec Delta

## ADDED Requirements

### Requirement: Project chosen from the catalogue
Avant chaque lettre ou brouillon, le projet à citer SHALL être choisi par le programme : celui dont les technologies (la partie de la description avant « ; ») partagent le plus de mots avec l'offre ou l'activité de l'entreprise. À égalité, le choix SHALL dépendre du texte de la cible : toujours le même pour une cible, variable d'une cible à l'autre. Pour une offre, le choix SHALL être celui annoncé à la notation.

#### Scenario: Different offers, different projects
- **WHEN** une offre Rust et une offre React sont rédigées avec un catalogue décrivant un projet Rust et un projet React
- **THEN** chaque lettre reçoit le projet correspondant à sa technologie

#### Scenario: Companies with the same activity
- **WHEN** plusieurs entreprises « Programmation informatique » ne ressemblent à aucun projet
- **THEN** elles ne reçoivent pas toutes le même projet, et la même entreprise reçoit toujours le même

### Requirement: Chosen project described to the writer
Le message au rédacteur SHALL donner le nom exact et la description du projet retenu, avec la consigne de le désigner par ce nom, et SHALL NOT contenir d'URL. Le lien sous la signature SHALL suivre le nom cité, sans tenir compte de la casse ni des accents.

#### Scenario: Writer message
- **WHEN** le projet retenu est « VibeDiff »
- **THEN** le message contient « VibeDiff », sa description, et aucune URL

#### Scenario: Link follows the cited name
- **WHEN** la lettre cite « Nanodrop » et que le catalogue contient « NanoDrop »
- **THEN** le lien de NanoDrop figure sous la signature
