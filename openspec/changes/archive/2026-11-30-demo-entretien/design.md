# Design

## Context

- Le dashboard lit `DB_PATH` (`web/src/lib/server/db.ts:40`), `CONFIG_PATH` (par défaut `../config/recherches.yaml`, `web/src/lib/server/config.ts:8`) et `PORT` (`web/scripts/start.js:2-5`, l'hôte est forcé à `127.0.0.1`). Il ne crée ni ne migre de tables : la base doit exister et être migrée.
- Le schéma appartient à Python : `migrer(url)` (Alembic, `denicheur.db.base`), déjà utilisé par `web/tests/creer_base.py`.
- `run --dry-run` coupe seulement Telegram (`__main__.py:82-83`). Il écrit toujours dans la base, appelle Ollama par `ollama_actif` et lit la boîte Gmail si `GMAIL_USER` et `GMAIL_APP_PASSWORD` sont définis (`__main__.py:85-86`). `load_secrets` traite une variable vide comme absente (`config.py:114-117`). `load_dotenv()` ne remplace pas une variable déjà présente dans l'environnement.
- Une note du LLM prend environ 16 s par offre (moyenne de la table `scores`). Un run limité à l'alternance peut durer plusieurs minutes, avec un plafond `llm_max_duree_run_s: 900`.
- La base e2e (`web/e2e/graine.ts`) sert les tests de navigateur et doit rester telle quelle : elle contient volontairement une chaîne XSS.

## Goals / Non-Goals

**Goals:**
- une seule commande pour obtenir un tableau de bord de démo prêt en quelques secondes ;
- un contenu déterministe et testable hors réseau ;
- l'isolation complète par rapport aux données réelles.

**Non-Goals:**
- démontrer le bot Telegram : il n'a qu'un chat, le vrai ;
- démontrer la rédaction de lettres ou le dépôt de brouillons Gmail ;
- ajouter un mode hors ligne aux sources ;
- changer le code de l'application, du run ou du bot ;
- capturer des écrans ou des vidéos.

## Decisions

1. **Base créée en Python, avec les tables SQLAlchemy.** `scripts/demo.py` supprime `demo/demo.db` (et ses fichiers `-wal` et `-shm`), appelle `migrer("sqlite:///…")`, puis insère les données avec les objets `Table` de `denicheur.db.tables`. Les tests pytest peuvent ainsi vérifier la base hors réseau, avec la même pile que le reste du projet.
   *Alternative écartée* : étendre `web/e2e/graine.ts`. Elle mélangerait les données de test et de présentation, et ses helpers figent les points forts et le résumé (`donnees-de-test.ts:44`).

2. **Données dans un module à part, `scripts/demo_donnees.py`.** Il contient des listes littérales : entreprises fictives, offres (titre, commune réelle des Yvelines ou des Hauts-de-Seine, distance, description courte, note, points forts, points faibles, résumé, projet à citer), candidatures avec leur statut et leur historique, brouillons, exécutions. Les noms d'entreprises sont inventés et ne doivent correspondre à aucune entreprise connue. Les SIRET sont dans la plage `99999…`, distincte des `1111…` et `2222…` des tests. Les URL pointent vers `https://exemple.fr/demo/…`.

3. **Dates relatives au jour du lancement.** `creer_base(chemin, jour)` reçoit le jour, conformément à la règle de temps injecté. Chaque date vaut `jour - n jours`, et le `main` passe la date du jour. Le contenu est le même d'un lancement à l'autre et la démo paraît toujours récente.

4. **Garde d'isolation explicite.** Avant toute écriture, `verifier_chemin(demo, racine)` résout le chemin de la base de démo. Elle refuse si ce chemin est `racine/denicheur.db` ou s'il sort du dossier `demo/`.

5. **Dashboard lancé par sous-processus.** Il est démarré avec `node web/scripts/start.js` (`cwd=web`), `PORT=3001` et `DB_PATH=<chemin absolu de la démo>`. `CONFIG_PATH` reste par défaut : la vraie config ne contient ni secret ni donnée personnelle. Si `web/build/index.js` est absent, un message demande de lancer `cd web && npm run build`. Ctrl+C arrête le serveur.
   *Alternative écartée* : `npm start`. Il ajoute un shell sous Windows et rend l'arrêt moins fiable.

6. **Pipeline lancé dans un environnement filtré.** `py scripts/demo.py pipeline` lance `py -m denicheur run --mode alternance --dry-run`. L'environnement est copié depuis `os.environ` avec `DATABASE_URL=sqlite:///<démo>`, et avec `GMAIL_USER`, `GMAIL_APP_PASSWORD`, `TELEGRAM_BOT_TOKEN` et `TELEGRAM_CHAT_ID` fixés à `""`. Comme ces variables existent déjà, `load_dotenv()` ne les remplace pas, et `load_secrets` les considère comme absentes. L'option `--mode alternance` limite le run à la seule source La bonne alternance. Une fonction pure `environnement_pipeline(env, chemin)` construit cet environnement, ce qui la rend testable.

7. **Pas-à-pas `docs/demo-entretien.md`.** Il comprend :
   - la préparation la veille : build du dashboard, `ollama pull`, un essai complet ;
   - le déroulé en 5 minutes : lancer le pipeline en arrière-plan dès le début, faire le tour du tableau de bord pendant qu'il tourne, recharger à la fin ;
   - les messages clés : 100 % local et gratuit, humain dans la boucle, 757+ tests, OpenSpec ;
   - les réponses aux questions probables ;
   - le plan B si le réseau ou Ollama manque : la base fictive suffit.

## Risks / Trade-offs

- [Le run de démo dure plusieurs minutes] → le lancer au début de la présentation. Le pas-à-pas en tient compte, et le tableau de bord reste utilisable pendant le run (spec `dashboard-app`, *Concurrent writers*).
- [Le réseau ou l'API La bonne alternance tombe le jour de l'entretien] → la base fictive suffit à la démo. Le run affiche ses erreurs sans abîmer la base.
- [Les offres réelles récupérées en direct affichent de vrais noms d'employeurs] → ce sont des annonces publiques, pas des données du candidat. Le pas-à-pas le signale.
- [Une future migration casse les inserts de démo] → `tests/test_demo.py` crée la base au schéma courant à chaque `pytest`.
- [Un nom inventé ressemble par hasard à une vraie entreprise] → choisir des noms descriptifs et génériques, et faire relire la liste par l'utilisateur à l'étape de validation.

## Open Questions

- Le nombre exact d'offres (25 à 35) et la répartition alternance/stage peuvent s'ajuster pendant l'implémentation sans toucher à la spec.
