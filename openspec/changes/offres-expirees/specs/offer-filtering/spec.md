# Spec Delta

## ADDED Requirements

### Requirement: Expired link check at collection
Après le préfiltre, chaque nouvelle offre sans motif de rejet dont le lien n'est pas sur Indeed ni Adzuna SHALL être visitée une fois, dans la limite d'un nombre maximal par run, avec un délai court par requête. L'offre SHALL recevoir le motif `lien_expire` si la réponse finale (après redirections) a le code 404 ou 410, ou si son texte contient une formule d'expiration connue (« n'est plus disponible », « a expiré », « offre expirée », « n'est plus en ligne », « no longer available », « has expired »), sans tenir compte de la casse ni des accents. Dans tous les autres cas, y compris 401, 403, captcha, délai dépassé ou erreur réseau, l'offre SHALL être gardée sans motif. La vérification SHALL ne jamais interrompre la collecte.

#### Scenario: Page not found
- **WHEN** le lien d'une nouvelle offre LBA renvoie 404 après redirection
- **THEN** l'offre est enregistrée avec le motif `lien_expire` et n'entre pas dans le digest

#### Scenario: Expiry text
- **WHEN** la page répond 200 et contient « Cette offre n'est plus disponible »
- **THEN** le motif est `lien_expire`

#### Scenario: Blocked page
- **WHEN** la page répond 403 ou présente un captcha
- **THEN** l'offre n'a pas de motif de rejet

#### Scenario: Timeout
- **WHEN** la requête dépasse le délai
- **THEN** l'offre n'a pas de motif de rejet et la collecte continue

#### Scenario: Indeed and Adzuna not visited
- **WHEN** une nouvelle offre a un lien `indeed.com` ou `adzuna.fr`
- **THEN** aucune requête n'est faite vers ce lien

#### Scenario: Cap reached
- **WHEN** le nombre maximal de vérifications du run est atteint
- **THEN** les offres suivantes sont gardées sans être visitées
