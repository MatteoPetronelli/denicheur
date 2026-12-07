# Design

## Context

`_collecter_sources` (`pipeline/run.py`) enchaîne `dedupliquer` → `appliquer_geo` → `prefiltrer` (pur, pose `motif_rejet`) → `inserer_offre`. `urls_connues` / `cles_connues` couvrent toutes les offres, rejetées comprises. Le kanban (`web/src/lib/server/tableau.ts`) range en « Nouvelles » les offres notifiées sans ligne `candidatures`, et en « écartées » celles en `ignoree`. Les transitions (`repo._TRANSITIONS`) permettent `ignoree` depuis tout statut.

Sondage manuel du 2026-12-07 : `fr.indeed.com/viewjob?jk=…` → 401, `www.adzuna.fr/details/…` → 403 avec un client HTTP ordinaire.

## Goals / Non-Goals

**Goals:** écarter avant le digest ce qui est vérifiable honnêtement ; un clic pour le reste, et que ça ne revienne pas.

**Non-Goals:** contourner l'anti-robot (navigateur piloté, en-têtes falsifiés) ; revérifier les offres déjà en base ; seuil d'âge par source.

## Decisions

- **Module `pipeline/liens.py`**, `verifier_liens(offres, client, maximum) -> list[Offre]` : garde le préfiltre pur ; appelé entre `prefiltrer` et l'insertion. Client `httpx.Client(follow_redirects=True, timeout=8)` créé dans `__main__._run` et passé par `Deps` (injectable, `MockTransport` en test). User-Agent honnête et sans donnée personnelle (`Denicheur/1.0 (outil personnel)`).
- **Domaines non visités** : constante `{"indeed.com", "adzuna.fr", "adzuna.com"}` comparée au suffixe de l'hôte. Inutile de payer une requête qui répond toujours 401/403.
- **Lecture bornée** : `client.stream`, premiers 300 Ko décodés, texte normalisé avec la fonction de normalisation déjà utilisée par la déduplication (minuscules, sans accents) puis recherche des formules. Pas de parseur HTML.
- **Plafond** : 40 visites par run (constante) ; à 8 s par lien au pire, 5 min 20 s, sous la limite de 30 min de la tâche.
- **Bouton `o`** : `repo.marquer_expiree(session, offre_id, now) -> bool` met `motif_rejet = "lien_expire"` puis appelle `_marquer(..., IGNOREE)` seulement si le statut est `None` ou `interessante`. Faux si le motif était déjà `lien_expire`. Pas de nouveau statut : le kanban et les stats fonctionnent sans changement.
- **Clavier** : « ⌛ Expirée » ajouté à la ligne de « 📄 Lettre PDF ».

## Risks / Trade-offs

- [Faux positif : une page qui cite « a expiré » ailleurs, ex. FAQ] → formules courtes mais spécifiques ; la page n'est lue que pour les nouvelles offres retenues ; le motif est visible dans le dashboard.
- [Jobtome : lien de suivi qui compte un clic] → sans conséquence pour l'utilisateur ; accepté.
- [Indeed/Adzuna toujours non vérifiés] → bouton ; documenté.
