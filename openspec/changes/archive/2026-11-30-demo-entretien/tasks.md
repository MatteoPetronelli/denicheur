# Tasks

## Lot 1 — Base de démo

Skills : tdd-workflow, database-design, mutation-verified-testing. Premier pas bloquant : test rouge de `creer_base`.

- [x] 1.1 Écrire `tests/test_demo.py` : `creer_base(tmp_path / "demo" / "demo.db", jour=date(2026, 12, 1))` crée une base migrée avec au moins 25 offres notées (alternance et stage), au moins 20 entreprises, au moins une candidature par statut `interessante`, `candidature_envoyee`, `relancee`, `entretien`, `offre`, `refus` et `sans_reponse`, des brouillons et au moins 10 exécutions sur 14 jours. Les scores sont entre 0 et 100 et les points forts forment une liste JSON non vide. Vérifier que ce test échoue.
- [x] 1.2 Ajouter des tests de confidentialité : aucune valeur ne correspond à un téléphone français (`0[1-9]( ?\d\d){4}`) ni à une adresse e-mail, aucune valeur ne contient une ligne de `profile/identite.md` (test ignoré si le fichier est absent), tous les SIRET commencent par `99999` et font 14 chiffres, toutes les URL commencent par `https://exemple.fr/demo/`. Ajouter un test de déterminisme : deux créations avec le même `jour` donnent des lignes identiques. Vérifier qu'ils échouent.
- [x] 1.3 Créer `scripts/demo_donnees.py` : entreprises et offres fictives, en français, avec des communes réelles des Yvelines et des Hauts-de-Seine. Chaque offre a son score, ses points forts, ses points faibles, son résumé, son projet à citer et éventuellement une alerte. Le module contient aussi les candidatures avec leur statut et leurs dates relatives, des brouillons propres (e-mail, lettre, relance) et les exécutions.
- [x] 1.4 Créer dans `scripts/demo.py` les fonctions `creer_base(chemin, jour)`, qui supprime les fichiers `.db`, `-wal` et `-shm`, appelle `migrer()` puis insère avec les `Table` de `denicheur.db.tables`, et `verifier_chemin(chemin, racine)`. Vérifier que les tests 1.1 et 1.2 passent, puis qu'une mutation (insérer une adresse e-mail dans un brouillon, retirer un statut) les fait échouer.
- [x] 1.5 Tests de `verifier_chemin` : refus si le chemin désigne `racine/denicheur.db` ou sort de `racine/demo/`, avec un message en français et sans aucun fichier créé. Accepté pour `racine/demo/demo.db`. Ajouter `demo/` à `.gitignore`.

## Lot 2 — Lanceur

Skills : tdd-workflow. Premier pas bloquant : test rouge de `environnement_pipeline`.

- [x] 2.1 Tester `environnement_pipeline(env, chemin)`. Elle doit renvoyer une copie de l'environnement avec `DATABASE_URL=sqlite:///<chemin absolu>`, et avec `GMAIL_USER`, `GMAIL_APP_PASSWORD`, `TELEGRAM_BOT_TOKEN` et `TELEGRAM_CHAT_ID` fixés à `""`, sans modifier `env`. Vérifier que `load_secrets` sur ce résultat donne un `gmail_user` à `None` et l'URL de la démo, et que `load_dotenv()` n'écrase pas ces valeurs vides (test avec un `.env` temporaire). Vérifier que ces tests échouent.
- [x] 2.2 Implémenter `environnement_pipeline` et la sous-commande `pipeline`, qui lance `py -m denicheur run --mode alternance --dry-run` avec cet environnement, `cwd` à la racine du projet, et renvoie son code de sortie. Vérifier que 2.1 passe.
- [x] 2.3 Implémenter la commande par défaut. Elle appelle `verifier_chemin` puis `creer_base(…, date.today())`, vérifie que `web/build/index.js` existe (sinon elle affiche `cd web && npm run build` et sort avec le code 1), lance `node scripts/start.js` dans `web/` avec `PORT=3001` et `DB_PATH` sur la démo, affiche `Démo : http://127.0.0.1:3001` et s'arrête proprement sur Ctrl+C. Tester le cas sans build avec un dossier temporaire.

## Lot 3 — Pas-à-pas et vérification

Skills : browser-proof, avoid-ai-writing. Premier pas bloquant : la démo tourne sur le port 3001.

- [x] 3.1 Écrire `docs/demo-entretien.md` : préparation la veille, commandes, déroulé minuté sur 5 minutes (problème, architecture, tableau de bord avec les pages à montrer, pipeline en direct lancé au début, choix techniques), réponses aux questions probables, plan B hors ligne. Passer le texte au skill avoid-ai-writing.
- [x] 3.2 Ajouter au README une ligne dans la table des commandes (`py scripts/demo.py` et `py scripts/demo.py pipeline`) avec un lien vers le pas-à-pas.
- [x] 3.3 Vérification réelle. Le tableau de bord réel tourne sur le port 3000 pendant que la démo tourne sur le port 3001. Parcourir dans le navigateur les pages kanban, offres, entreprises, fiche, statistiques et projet sur le port 3001 : aucune donnée réelle, chaque colonne remplie, aucune erreur dans la console. Lancer `py scripts/demo.py pipeline` : le bilan s'affiche, aucune connexion IMAP n'a lieu, les nouvelles offres apparaissent sur le port 3001. Vérifier que la taille et la date de modification de `denicheur.db` n'ont pas changé.
- [x] 3.4 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Faire relire à l'utilisateur la liste des noms d'entreprises fictives avant l'archive.
- Archiver le change après revue (`/openspec-archive-change`).
