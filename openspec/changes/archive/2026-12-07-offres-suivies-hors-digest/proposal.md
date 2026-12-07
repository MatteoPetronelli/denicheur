# Proposal

## Why

Des offres ignorées reviennent dans le digest : un appui sur un de leurs boutons répond qu'elles sont déjà ignorées. Le digest et les alertes immédiates choisissent les offres « pas encore notifiées » sans regarder le suivi ; une offre ignorée (ou gardée, ou postulée) avant son envoi, par exemple depuis le tableau de bord, part donc quand même.

## What Changes

- Le digest et les alertes immédiates excluent toute offre qui a déjà un suivi, quel que soit son statut.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `telegram-digest`: une offre suivie n'est jamais proposée.

## Impact

- `offres_a_notifier` (`src/denicheur/db/repo.py`), seule requête commune au digest et aux alertes ; test dans `tests/test_telegram.py`.
- Aucune migration. Les messages déjà reçus dans Telegram ne changent pas.
