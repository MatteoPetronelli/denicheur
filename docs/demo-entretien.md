# Démo d'entretien : Dénicheur en 5 minutes

Cette démo tourne sur une base fictive : aucune vraie candidature, aucun vrai nom d'entreprise, aucune coordonnée. La vraie base (`denicheur.db`), la boîte Gmail et le chat Telegram ne sont jamais touchés.

## La veille

1. Construire le tableau de bord : `cd web && npm run build`.
2. Vérifier qu'Ollama a le modèle : `ollama list` doit montrer `llama3.1:8b`, sinon `ollama pull llama3.1:8b`.
3. Faire un essai complet (les deux commandes ci-dessous) et fermer les onglets sur le port 3000, pour ne pas montrer la vraie base par erreur.
4. Ouvrir le dépôt dans l'éditeur sur `src/denicheur/pipeline/run.py` et sur `openspec/specs/`, pour pouvoir montrer du code si on le demande.

## Les commandes

| Commande | Effet |
|---|---|
| `py scripts/demo.py` | Recrée `demo/demo.db` et ouvre le tableau de bord de démo sur http://127.0.0.1:3001 (Ctrl+C pour arrêter). |
| `py scripts/demo.py pipeline` | Dans un second terminal : collecte La bonne alternance, notation par Ollama, écriture dans la base de démo. Ni Gmail ni Telegram. Comptez de 30 secondes à quelques minutes selon le nombre d'offres nouvelles. |

Si le message « Base de démo utilisée par un autre processus » apparaît, un tableau de bord de démo tourne encore : arrêtez-le avant de relancer.

## Le déroulé (5 minutes)

**0:00 – Le problème (30 s).** « Chercher une alternance, c'est trier chaque jour des dizaines d'annonces sur plusieurs sites et dans des e-mails d'alerte, puis suivre ses candidatures. J'ai construit un outil qui fait le tri et le suivi à ma place, et qui me laisse la décision. »

**0:30 – Lancer le pipeline (15 s).** Dans le second terminal : `py scripts/demo.py pipeline`. « Il interroge l'API de La bonne alternance et fait noter chaque offre par un modèle de langage qui tourne sur ma machine. Je reviens au résultat à la fin. »

**0:45 – L'architecture (1 min).** À dire avec ses mots :
- des **sources** : l'API La bonne alternance, l'API Adzuna pour les stages, les e-mails d'alerte d'Indeed, Jobtome et LinkedIn lus en IMAP, en lecture seule, avec un analyseur par source ;
- des **filtres** sans IA : zone de 25 km, mots-clés du titre, niveau de diplôme, doublons. La plupart des annonces s'arrêtent là ;
- la **notation** par Ollama (`llama3.1:8b`, température 0, modèle et réglages fixes pour que les notes restent comparables) à partir d'un profil sans donnée personnelle ;
- une base **SQLite** commune, un **bot Telegram** pour le résumé du jour et le suivi, ce **tableau de bord** SvelteKit, et le Planificateur de tâches Windows pour l'exécution.

**1:45 – Le tableau de bord (2 min)**, sur http://127.0.0.1:3001 :
1. **Candidatures** : le kanban, de « Nouvelles » à « Offre reçue ». Ouvrir le menu « Déplacer » d'une carte : chaque changement passe par un formulaire, rien ne bouge tout seul.
2. Cliquer sur une carte en **Entretien** : la fiche montre la note, la distance et le brouillon de lettre. « Les brouillons sont rédigés par le modèle local et déposés dans Gmail. L'outil n'envoie jamais rien : c'est moi qui relis et qui envoie. »
3. **Offres** : la liste filtrable, avec la note et le motif quand une offre a été écartée.
4. **Entreprises** : la prospection pour les candidatures spontanées, à partir des données publiques SIRENE et des recruteurs de La bonne alternance. Une petite liste est proposée chaque jour.
5. **Statistiques** : l'entonnoir (offres vues → retenues → notées → envoyées) et la répartition par statut.

**3:45 – Le résultat du pipeline (30 s).** Lire le bilan dans le terminal (« Collectées … · retenues … · notées … »), recharger **Offres** : les nouvelles annonces sont là, notées, avec leurs points forts et leurs points faibles. Ce sont de vraies annonces publiques du jour.

**4:15 – Les choix techniques (45 s).**
- **100 % local et gratuit** : pas d'API payante, pas de cloud. Le modèle tourne sur un GPU portable de 6 Go.
- **L'humain décide** : l'outil trie, rédige et rappelle, mais n'envoie aucune candidature.
- **Qualité** : plus de 750 tests Python (pytest, hors réseau, faux modèle, temps injecté), ruff, mypy, plus des tests Vitest et Playwright pour le tableau de bord, avec un audit d'accessibilité.
- **Méthode** : chaque évolution passe par une spécification OpenSpec (proposition, spec, design, tâches) avant le code. Le développement est assisté par IA (Claude Code), et je relis et teste tout ce qui est produit.

## Questions probables

- **« Pourquoi un modèle local plutôt qu'une API ? »** Le coût (zéro), la confidentialité (mon profil ne sort pas de ma machine) et la reproductibilité (modèle figé). En échange, chaque note prend environ 16 secondes : le pipeline tourne donc tout seul, en tâche planifiée, et je ne lis que le résumé.
- **« Comment savez-vous que les notes sont bonnes ? »** Température 0, sortie JSON validée par pydantic, et un script de comparaison de modèles (`scripts/compare_modeles.py`) pour mesurer les écarts avant de changer de modèle.
- **« Et le scraping ? »** Aucun : uniquement des API publiques et mes propres e-mails d'alerte, en lecture seule. Pas de contournement de CAPTCHA.
- **« Qu'est-ce qui a été le plus difficile ? »** Les e-mails d'alerte : trois formats différents qui changent sans prévenir. Chaque source a son analyseur et ses fixtures d'e-mails réels anonymisés.
- **« Qu'avez-vous fait vous-même, et qu'a fait l'IA ? »** Je rédige les spécifications, je découpe le travail en lots, je relis chaque changement et je vérifie que les tests échouent quand on casse le code. L'IA écrit une grande partie du code sous ce cadre.

## Plan B

- **Pas de réseau ou pas d'Ollama** : ne pas lancer le pipeline. La base fictive suffit pour tout le tableau de bord. Le pipeline affiche ses erreurs sans abîmer la base.
- **Pas de PC** : les captures d'écran du README (`docs/captures/`) viennent elles aussi d'une base fictive.
