# Design

## Context

`offres_a_notifier` sert au digest (`telegram/digest.py`) et aux alertes (`pipeline/run.py`). `offres_du_jour` exclut déjà les offres suivies avec une sous-requête sur `candidatures`.

## Decisions

- Reprendre la même sous-requête dans `offres_a_notifier` : un seul point, les deux appelants sont couverts. Alternative écartée : marquer `notifiee_le` au moment d'ignorer, qui ferait mentir la date et obligerait à le faire dans le bot et dans le tableau de bord.

## Risks / Trade-offs

- [Une offre « gardée » depuis le tableau de bord ne sera jamais envoyée dans Telegram] → elle est déjà connue de l'utilisateur et visible dans le kanban.
