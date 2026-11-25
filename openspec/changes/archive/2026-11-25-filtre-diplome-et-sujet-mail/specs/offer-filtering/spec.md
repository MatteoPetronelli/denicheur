## MODIFIED Requirements

### Requirement: Prefilter rules
Le préfiltre SHALL appliquer dans l'ordre `piste_autre`, `expiree`, `trop_ancienne`, `mot_exclu:<mot>`, `mots_cles_absents`, `diplome_trop_eleve`, `teletravail` ; la première règle déclenchée donne le motif. `diplome_trop_eleve` SHALL se déclencher quand le titre ou la description exige Bac+4, Bac+5 ou un Master et ne mentionne ni Bac+2, ni Bac+3, ni Licence. Les offres rejetées restent dans le résultat avec leur motif.

#### Scenario: Retained offers on fixture
- **WHEN** la fixture est filtrée avec `now = 2026-11-16T09:00+01:00`
- **THEN** exactement ITIC et Woodoo n'ont pas de motif de rejet

#### Scenario: Excluded word
- **WHEN** le titre contient « Confirmé » (Capgemini)
- **THEN** le motif est `mot_exclu:confirme`

#### Scenario: Missing keywords
- **WHEN** le titre ne contient aucun mot-clé (MGEN, Wavestone récent)
- **THEN** le motif est `mots_cles_absents`

#### Scenario: Degree too high
- **WHEN** la description dit « Formation Bac+5 en informatique » sans autre niveau
- **THEN** le motif est `diplome_trop_eleve`

#### Scenario: Bac+3 wins
- **WHEN** la description dit « Bac+3 à Bac+5 » ou « Bac +3/+5 »
- **THEN** l'offre n'a pas de motif `diplome_trop_eleve`

#### Scenario: Master word inside a title
- **WHEN** le titre contient « Scrum Master » et aucun niveau
- **THEN** l'offre n'a pas de motif `diplome_trop_eleve`

#### Scenario: Remote work excluded
- **WHEN** une offre autorise du télétravail, même partiel (`remote` autre qu'absent ou `onsite`), et que `inclure_teletravail` est faux
- **THEN** le motif est `teletravail`, car l'école exige du présentiel

#### Scenario: Too old
- **WHEN** une offre est publiée il y a plus de 30 jours
- **THEN** le motif est `trop_ancienne`
