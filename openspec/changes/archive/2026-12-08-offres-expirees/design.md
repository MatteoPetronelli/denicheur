# Design

## Context

Le kanban (`web/src/lib/server/tableau.ts`) range en « Nouvelles » les offres notifiées sans ligne `candidatures`, et en « écartées » celles en `ignoree`. Les transitions (`repo._TRANSITIONS`) permettent `ignoree` depuis tout statut. `urls_connues` / `cles_connues` couvrent toutes les offres, rejetées comprises.

Sondage du 2026-12-07 avec un client HTTP ordinaire : Indeed `viewjob` → 401, Adzuna `details` → 403, LinkedIn → 429 ou 404 selon la requête.

## Goals / Non-Goals

**Goals:** un clic pour écarter une offre expirée, et qu'elle ne revienne pas.

**Non-Goals:** vérification automatique des liens ; contourner un anti-robot ; seuil d'âge par source.

## Decisions

- **`repo.marquer_expiree(session, offre_id, now) -> bool`** met `motif_rejet = "lien_expire"` puis passe le suivi à `ignoree` seulement si le statut est `None` ou `interessante`. Faux si le motif était déjà posé. Pas de nouveau statut : le kanban et les stats fonctionnent sans changement.
- **Clavier** : « ⌛ Expirée » sur la ligne de « 📄 Lettre PDF » ; après l'appui, un bouton inerte « ⌛ Marquée expirée ».
- **Pas de vérification automatique** : mesurée avant branchement, elle n'aurait couvert que 5 offres sur 357, avec un risque de rejeter à tort sur les sites limitant le débit.

## Risks / Trade-offs

- [Le bouton ne marque qu'après coup : l'utilisateur voit chaque offre expirée une fois] → accepté.
- [Les messages déjà reçus n'ont pas le bouton] → seules les nouvelles offres l'affichent.
