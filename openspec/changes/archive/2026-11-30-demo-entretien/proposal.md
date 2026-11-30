# Proposal

## Why

Dénicheur est le projet le plus parlant du portfolio pour un entretien d'alternance, mais la seule façon de le montrer aujourd'hui est d'ouvrir la vraie base : les vraies candidatures, les entreprises démarchées et les brouillons s'afficheraient à l'écran. La base de démonstration des tests e2e (`web/e2e/graine.ts`) est trop pauvre pour une présentation (4 offres, un brouillon qui contient une chaîne de test XSS). Il faut une démo reproductible, présentable et sans aucune donnée réelle, prête à lancer en une commande avant un entretien.

## What Changes

- Une base de démonstration synthétique et réaliste, recréée à la demande dans un fichier séparé (`demo/demo.db`). Elle contient une trentaine d'offres d'alternance et de stage avec leur note, leurs points forts, leurs points faibles, leur résumé et le projet à citer, des entreprises à démarcher, des candidatures à chaque statut du kanban, des brouillons propres et deux semaines d'exécutions. Toutes les entreprises et tous les textes sont fictifs.
- Un lanceur de démo, `py scripts/demo.py`, qui recrée cette base puis démarre le tableau de bord dessus sur le port **3001**. Le tableau de bord réel (port 3000) et `denicheur.db` ne sont jamais touchés.
- Une démonstration du pipeline en direct : `py scripts/demo.py pipeline` lance `run --dry-run` sur la base de démo avec Ollama en local. La lecture de la boîte Gmail est coupée et rien n'est envoyé sur Telegram. Les nouvelles offres apparaissent ensuite dans le tableau de bord de démo.
- Un pas-à-pas d'entretien en cinq minutes, `docs/demo-entretien.md` : le problème, l'architecture, le tableau de bord, le pipeline et les choix techniques (100 % local, humain dans la boucle, tests).

Rien ne change dans le comportement de l'application, du bot ni du run.

## Capabilities

### New Capabilities
- `demo-environment`: environnement de démonstration isolé de Dénicheur. Il couvre la base synthétique, son lancement avec le tableau de bord et le run de démo, avec la garantie qu'aucune donnée réelle n'est lue ni écrite.

### Modified Capabilities
<!-- Aucune : le dashboard lit déjà DB_PATH et PORT, le run lit déjà DATABASE_URL. -->

## Impact

- **Nouveaux fichiers :**
  - `scripts/demo.py` : création de la base et lancement de la démo ;
  - `tests/test_demo.py` : tests hors réseau ;
  - `docs/demo-entretien.md` : le pas-à-pas d'entretien.
- **Modifications :**
  - `.gitignore` : ajout de `demo/` ;
  - `README.md` : une ligne dans la table des commandes.
- **Réutilisé sans changement :**
  - `denicheur.db.base.migrer` : schéma Alembic ;
  - les tables SQLAlchemy de `denicheur.db.tables` ;
  - `DB_PATH` et `PORT` dans `web/scripts/start.js` et `web/src/lib/server/db.ts` ;
  - `DATABASE_URL`, `GMAIL_USER` et `GMAIL_APP_PASSWORD` lus par `load_secrets`.
- **Dépendances :** aucune nouvelle. Le pipeline en direct a besoin du réseau (API La bonne alternance) et d'Ollama. Sans eux, la démo du tableau de bord fonctionne seule.
- **Données :** aucune donnée réelle n'est copiée, lue ni affichée. La base de démo est ignorée par git.
