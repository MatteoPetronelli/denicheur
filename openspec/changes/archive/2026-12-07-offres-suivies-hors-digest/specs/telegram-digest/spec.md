# Spec Delta

## ADDED Requirements

### Requirement: Tracked offers are never proposed
Le digest et les alertes immédiates SHALL exclure toute offre qui a déjà un suivi (`ignoree`, `interessante`, `candidature_envoyee` ou un statut ultérieur), même si elle n'a jamais été notifiée.

#### Scenario: Ignored before being sent
- **WHEN** une offre notée au-dessus du seuil est ignorée avant d'avoir été notifiée
- **THEN** ni le digest ni une alerte immédiate ne l'envoient

#### Scenario: Applied before being sent
- **WHEN** une offre est marquée postulée ou gardée avant d'avoir été notifiée
- **THEN** elle n'est pas envoyée
