# Spec Delta

## ADDED Requirements

### Requirement: Expired offer button
Le clavier d'une offre SHALL porter « ⌛ Expirée » (`o:<offre_id>`). Un appui SHALL poser le motif `lien_expire` sur l'offre, SHALL passer sa candidature à `ignoree` si elle n'existe pas ou est `interessante`, SHALL laisser intact un suivi plus avancé, SHALL répondre en français et SHALL remplacer le clavier par « ⌛ Marquée expirée » inerte. Un second appui SHALL ne rien changer et répondre que c'est déjà fait.

#### Scenario: New offer marked expired
- **WHEN** l'utilisateur appuie sur « ⌛ Expirée » d'une offre sans suivi
- **THEN** l'offre a le motif `lien_expire`, sa candidature est `ignoree`, le clavier devient « ⌛ Marquée expirée » et l'appui reçoit une réponse

#### Scenario: Already applied
- **WHEN** « ⌛ Expirée » est pressé sur une offre `candidature_envoyee`
- **THEN** l'offre a le motif `lien_expire` et la candidature reste `candidature_envoyee`

#### Scenario: Pressed twice
- **WHEN** « ⌛ Expirée » est pressé une seconde fois
- **THEN** la base ne change pas et l'appui indique que c'est déjà fait

#### Scenario: Reposted offer
- **WHEN** une collecte ultérieure ramène la même offre (même URL, ou même entreprise, titre et commune)
- **THEN** elle n'est pas réinsérée et n'apparaît pas dans le digest
