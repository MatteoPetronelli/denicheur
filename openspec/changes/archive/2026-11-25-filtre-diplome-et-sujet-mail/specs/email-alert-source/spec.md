## MODIFIED Requirements

### Requirement: Piste from title
La piste SHALL être `alternance` si le titre contient « alternance », « alternant », « apprentissage » ou « apprenti », `stage` s'il contient « stage » ou « stagiaire ». Si le titre n'en dit rien, pour Jobtome et LinkedIn, la piste SHALL être déduite de la même façon du sujet du mail ; sinon `autre`. Le sujet d'un mail Indeed SHALL être ignoré.

#### Scenario: Alternance title
- **WHEN** le titre est « Alternance développeur web »
- **THEN** la piste vaut `alternance`

#### Scenario: Subject names the contract
- **WHEN** le titre est « Développeur Python » et le sujet d'un mail Jobtome est « Stage développeur / Paris - 18 postes vacants »
- **THEN** la piste vaut `stage`

#### Scenario: Title wins over subject
- **WHEN** le titre contient « alternance » et le sujet contient « stage »
- **THEN** la piste vaut `alternance`

#### Scenario: Indeed subject ignored
- **WHEN** le titre est « Développeur Python » et le sujet d'un mail Indeed contient « stage »
- **THEN** la piste vaut `autre`

#### Scenario: Other title
- **WHEN** ni le titre ni le sujet utilisable ne contiennent ces mots
- **THEN** la piste vaut `autre`
