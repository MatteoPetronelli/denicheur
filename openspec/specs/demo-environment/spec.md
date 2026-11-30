# demo-environment Specification

## Purpose
Montrer Dénicheur en entretien sur des données fictives et réalistes, dans un environnement isolé qui ne lit ni n'écrit jamais la vraie base, la vraie boîte mail ou le vrai chat Telegram.

## Requirements

### Requirement: Synthetic demo database
La commande de démo SHALL recréer à chaque lancement une base SQLite dédiée, migrée au schéma courant, remplie uniquement de données fictives : au moins 25 offres notées (alternance et stage) avec points forts, points faibles, résumé et projet à citer, au moins 20 entreprises, au moins une candidature par colonne du kanban, des brouillons et au moins 10 exécutions réparties sur deux semaines.

#### Scenario: Fresh database on each launch
- **WHEN** l'utilisateur lance la démo deux fois de suite
- **THEN** la base de démo est supprimée puis recréée avec le même contenu, ses dates étant calculées à partir du jour du lancement

#### Scenario: Every kanban column populated
- **WHEN** la base de démo vient d'être créée
- **THEN** elle contient au moins une candidature pour chacun des statuts `interessante`, `candidature_envoyee`, `relancee`, `entretien`, `offre`, `refus` et `sans_reponse`

#### Scenario: Scores readable by the dashboard
- **WHEN** la base de démo vient d'être créée
- **THEN** chaque offre notée a un score entre 0 et 100, une liste JSON non vide de points forts et un résumé en français

### Requirement: No real data in the demo
La base de démo SHALL ne contenir aucune donnée réelle : aucune donnée copiée de `denicheur.db`, aucune coordonnée du candidat (téléphone, e-mail, adresse, date de naissance), aucun SIRET ni nom d'entreprise réels. Tous les textes visibles SHALL être en français.

#### Scenario: No contact details
- **WHEN** on cherche dans la base de démo un numéro de téléphone français, une adresse e-mail ou le contenu de `profile/identite.md`
- **THEN** rien n'est trouvé

#### Scenario: Fictitious SIRET
- **WHEN** on lit les SIRET de la base de démo
- **THEN** chacun fait 14 chiffres et appartient à une plage réservée à la démo, distincte des SIRET des tests

### Requirement: Isolation from the real database
La démo SHALL écrire uniquement dans son dossier dédié et SHALL refuser de s'exécuter si le chemin de la base de démo désigne la base réelle du projet.

#### Scenario: Real database untouched
- **WHEN** l'utilisateur lance la démo puis le pipeline de démo
- **THEN** `denicheur.db` garde la même taille et la même date de modification

#### Scenario: Refusal on the real path
- **WHEN** le chemin de la base de démo désigne `denicheur.db`
- **THEN** la commande s'arrête avec un message en français et n'écrit rien

### Requirement: Demo dashboard on a separate port
La commande de démo SHALL démarrer le tableau de bord sur `127.0.0.1:3001`, branché sur la base de démo, sans arrêter ni modifier le tableau de bord réel sur le port 3000.

#### Scenario: Two dashboards side by side
- **WHEN** le tableau de bord réel tourne sur le port 3000 et l'utilisateur lance la démo
- **THEN** `http://127.0.0.1:3001` affiche les données fictives et `http://127.0.0.1:3000` affiche toujours la vraie base

#### Scenario: Dashboard not built
- **WHEN** le tableau de bord n'a pas encore été construit
- **THEN** la commande affiche en français la commande de construction à lancer et s'arrête sans démarrer de serveur

### Requirement: Live pipeline demo
La sous-commande `pipeline` SHALL lancer le run du Dénicheur en `--dry-run` sur la base de démo. Elle SHALL couper la lecture de la boîte Gmail, n'envoyer aucun message Telegram et afficher le bilan du run.

#### Scenario: Mailbox and Telegram off
- **WHEN** `.env` contient des identifiants Gmail et Telegram et l'utilisateur lance le pipeline de démo
- **THEN** le run ne se connecte pas à la boîte mail, n'envoie rien sur Telegram et écrit ses offres dans la base de démo

#### Scenario: New offers visible
- **WHEN** le pipeline de démo a noté de nouvelles offres
- **THEN** elles apparaissent au rechargement du tableau de bord de démo

#### Scenario: Offline
- **WHEN** le réseau ou Ollama est indisponible pendant le pipeline de démo
- **THEN** la commande affiche les erreurs du run en français et la base de démo reste utilisable par le tableau de bord
