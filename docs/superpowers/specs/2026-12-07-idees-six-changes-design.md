# Six changes OpenSpec issus de `idees.md`

## Contexte

`idees.md` (non suivi par git) liste cinq irritants constatés à l'usage de Dénicheur :
- des offres expirées sont proposées comme nouvelles ;
- l'utilisateur oublie de cliquer « Je postule », donc l'offre revient ;
- il adapte chaque CV à la main avec Claude ;
- les lettres citent toujours les mêmes projets (JO Paris, assistant boursier) ;
- l'exécution gêne quand un jeu tourne.

But : six changes OpenSpec prêts à implémenter, un lot à la fois, avec `/openspec-propose`. Ce document est le design commun. Chaque change en reprend sa section.

Contraintes du projet, qui restent vraies :
- tout est local et gratuit : Ollama `llama3.1:8b`, sans aucune nouvelle dépendance payante ;
- ce que voit l'utilisateur est en français ;
- aucun envoi automatique de candidature ;
- les données personnelles ne vont jamais dans git ;
- le modèle et les options LLM ne changent jamais entre requêtes du même type.

## Ordre proposé

1. `rappel-je-postule` (petit, gain immédiat)
2. `report-pendant-jeu` (petit, isolé)
3. `offres-expirees` (moyen)
4. `catalogue-projets` (moyen, prérequis du CV)
5. `cv-adapte-generation` (gros)
6. `cv-adapte-livraison` (moyen, dépend de 5)

---

## 1. `rappel-je-postule`

**Problème.** Après la lettre, rien ne rappelle de cliquer « ✅ Je postule ». Le suivi ne démarre pas, et l'offre peut revenir.

**Ce qu'on construit.**
- Ajouter une phrase finale au message d'accompagnement envoyé après la lettre et après le brouillon e-mail : « N'oublie pas de cliquer sur ✅ Je postule une fois la candidature envoyée, pour démarrer le suivi. » Le message vient de `accompagnement_telegram` dans `src/denicheur/telegram/messages_fr.py:154` et est appelé par `_livrer` dans `bot.py:112-143`.
- Le message d'accompagnement porte aussi le bouton « ✅ Je postule » (`p:<offre_id>`), en plus de `g:` (Gmail). L'utilisateur peut ainsi cliquer à l'endroit même où il lit le rappel. Pour un brouillon d'entreprise, on utilise le bouton `e` (envoyée).
- Fichiers : `messages_fr.py`, `keyboard.py` (clavier combiné), `bot.py`, plus les tests du bot et des messages.

**Hors périmètre.** Aucun rappel planifié, aucune modification du digest.

## 2. `report-pendant-jeu`

**Problème.** Pendant une partie, le run lance Ollama, ce qui charge le GPU et la RAM.

**Décision de l'utilisateur.** On reporte tout. Si un jeu tourne, `run` sort sans rien faire. La tâche horaire suivante rattrape le retard grâce aux horodatages existants (`_alternance_due`, `_stage_due` dans `pipeline/run.py:51-68`). Le bot n'est pas concerné.

**Ce qu'on construit.**
- Une clé `jeux:` dans `config/recherches.yaml`, validée par `config.py`, contenant la liste des noms de processus :
  - `FortniteClient-Win64-Shipping.exe`
  - `League of Legends.exe`
  - `VALORANT-Win64-Shipping.exe`
  - `Overwatch.exe`
  - `Minecraft.Windows.exe`
  - `javaw.exe` (Minecraft Java, avec un commentaire précisant qu'il couvre toute application Java)
- Une fonction `jeu_en_cours(noms) -> str | None` qui lance `tasklist /FO CSV /NH` (bibliothèque standard, sans `psutil`) et compare les noms sans tenir compte de la casse.
- Appel au début de `_run` dans `__main__.py:75`, avant `ollama_actif`. Si un jeu est trouvé : une ligne de log « Run reporté : <jeu> en cours », puis code de sortie 0. `--dry-run` subit le même test.
- Tests : la sortie de `tasklist` est simulée ; on vérifie la correspondance sans casse et le court-circuit de `_run`.

## 3. `offres-expirees`

> Révisé le 2026-12-07 : la vérification automatique est abandonnée (5 offres vérifiables sur 357). Seul le bouton est construit ; le change OpenSpec fait foi.

**Problème.** Des offres déjà expirées sont proposées comme nouvelles, pour Adzuna comme pour Indeed.

**Constat.** Les pages Indeed `viewjob` répondent 401 et les pages Adzuna `details` répondent 403 aux requêtes automatiques. On ne contourne pas leur anti-robot (navigateur piloté) : c'est fragile, contraire à leurs conditions d'utilisation, et ça risque un blocage.

**Décision.** L'utilisateur a rejeté le seuil d'âge. On retient un bouton, et une vérification automatique seulement là où la page répond.

**Ce qu'on construit.**
- **Bouton « ⌛ Expirée »** sur l'offre (`clavier_offre`, action `o`). Il pose `motif_rejet = "lien_expire"` sur l'offre et un statut terminal sur la candidature si elle existe. Il remplace ensuite le clavier par « ⌛ Marquée expirée ».
  - L'offre ne revient pas : la déduplication par URL et par `cle_dedup` (`pipeline/dedupe.py`, `repo.urls_connues` et `cles_connues`) couvre déjà les offres rejetées.
  - Le dashboard reçoit le motif comme les autres rejets. On vérifie que le kanban et les stats l'excluent.
- **Vérification à la collecte.** Dans `pipeline/run.py:84`, après `prefiltrer` et avant l'insertion, on visite les nouvelles offres non rejetées avec `httpx` (redirections suivies, délai court, nombre plafonné par run).
  - Rejet `lien_expire` sur une réponse 404 ou 410, ou sur un texte connu : « n'est plus disponible », « a expiré », « offre expirée », « n'est plus en ligne ».
  - Une réponse 401 ou 403, un captcha, un dépassement de délai ou une erreur réseau signifient « inconnu » : l'offre est gardée.
  - Concrètement, cela couvre LBA (redirections employeur), Jobtome et les sites employeurs. Indeed et Adzuna restent couverts par le bouton.
- Fichiers : nouveau module `pipeline/liens.py`, `run.py`, `keyboard.py`, `bot.py`, `repo.py` et éventuellement `web/` (libellé du motif).
- Tests : un transport `httpx.MockTransport` simule les cas 404, 200 avec texte d'expiration, 403 et timeout ; un test couvre le bouton `o`.

## 4. `catalogue-projets`

**Problème.** Le modèle ne voit jamais `profile/liens.md`. Le projet à citer est choisi par le scoring dans `profil.md`, où JO Paris et l'assistant boursier sont listés en premier. Un lien n'est ajouté que si son mot-clé apparaît dans le texte de la lettre. `{projet}` dans `lettre_modele.md` n'est jamais remplacé. RiftMind n'a pas de lien.

**Ce qu'on construit.** `liens.md` devient la seule source de vérité des projets.
- Format étendu, compatible avec l'existant : `projet <nom>: <url> | <une ligne : stack et ce que ça montre>`.
- `lire_liens` (`redaction/documents.py:72-89`) lit la description, qui est facultative.
- Le prompt de scoring liste les projets du catalogue (nom et description) dans un ordre neutre. Le modèle répond avec le **nom exact**, et ce nom est validé contre le catalogue. Si le nom est invalide, on se rabat de façon déterministe sur le projet dont les mots de la description recoupent le plus l'offre.
- La rédaction reçoit le nom et la description du projet choisi. Le lien ajouté à la lettre est celui du **projet choisi**, et non plus une recherche de sous-chaîne dans le texte. Le code remplace `{projet}`.
- Comme `profil.md` ne liste plus l'ordre des projets, le biais vient du catalogue.
- Tests :
  - un catalogue de 10 projets donne bien des choix différents selon l'offre (scoreur factice) ;
  - un nom invalide déclenche le repli ;
  - le lien correspond au projet choisi.
- Ce catalogue sert aussi à choisir les projets du CV (change 5).

## 5. `cv-adapte-generation`

**Ce que fait l'utilisateur aujourd'hui avec Claude.** Il réécrit la phrase d'accroche et choisit les projets mis en avant, selon le sujet (stage, alternance, ou entreprise démarchée). Il veut aussi passer les filtres ATS.

**Décision.** On garde son design à deux colonnes, mais le HTML est ordonné pour les ATS.

**Ce qu'on construit.**
- **Modèle** : un gabarit HTML local, tiré de `C:\Users\era92\Desktop\Matteo\CV\Sources\cv.html`, rangé hors git (par exemple `profile/cv_modele.html`, à ajouter au `.gitignore`).
  - Il contient des emplacements : `{accroche}`, `{recherche}` (ligne « Recherche de stage / d'alternance… »), `{projets}`, `{competences_ordre}`.
  - Tout le reste est fixe et écrit par l'utilisateur : contact, formations, expériences, langues.
- **LLM** (profil `llm.ecriture`, sortie JSON validée par pydantic), deux tâches seulement :
  1. l'accroche, de 2 à 3 phrases et d'une longueur bornée, reprenant les mots de l'offre **qui correspondent à des compétences réelles** du catalogue ;
  2. le choix de 2 projets parmi le catalogue (change 4), validés contre la liste.
  - Les compétences sont seulement **réordonnées** pour mettre en premier celles que cite l'offre. On n'ajoute jamais une compétence absente.
- **ATS** (sans mots cachés ni texte blanc) :
  - dans le HTML, le contenu principal vient avant la barre latérale, et la mise en page visuelle reste en CSS (`order` / `flex-direction`) ;
  - titres de section classiques ;
  - texte sélectionnable ;
  - aucune information dans une image ;
  - `<title>` et métadonnées propres.
- **PDF** : Edge en mode headless (`msedge.exe --headless --print-to-pdf`), déjà installé, sans aucune dépendance. Le chemin d'Edge est détecté, et on se rabat sur `which`. Si Edge est absent, on livre le HTML seul avec un message clair.
- Garde-fous :
  - texte fixe et emplacements échappés en HTML ;
  - si le JSON du LLM est invalide, une seule nouvelle tentative, puis repli sur l'accroche générique de la piste ;
  - aucun envoi du CV complet au LLM : on n'envoie que le catalogue, les compétences et l'offre, jamais l'identité.
- Tests : rendu du gabarit (échappement, emplacements), validation du JSON, appel d'Edge simulé, et contrôle de l'ordre ATS (le contenu principal précède la barre latérale dans le DOM).

## 6. `cv-adapte-livraison`

**Ce qu'on construit.**
- Le bouton « 📄 Lettre PDF » (`d`) devient **« 📄 Lettre + CV »**. Un clic produit la lettre comme aujourd'hui, puis le CV (change 5).
  - Pour les entreprises, le bouton `t` suit le même chemin.
  - Le plafond de 15 par jour pour les entreprises reste inchangé.
- Livraison Telegram par `send_document` (`telegram/api.py:34-50`) : le PDF et le HTML du CV, après les fichiers de la lettre, puis le message d'accompagnement (avec le rappel du change 1).
- Rangement des fichiers, sans jamais écraser un fichier existant (même mécanisme `open(..., "xb")` et suffixe ` (n)` que `ecrire_lettre`, dans `documents.py:190-216`) :
  - PDF : `C:\Users\era92\Desktop\Matteo\CV\PDF\Par entreprise\CV Matteo Petronelli - <Entreprise>.pdf`
  - HTML : `C:\Users\era92\Desktop\Matteo\CV\Sources\cv_<entreprise_slug>.html`
  - Les deux dossiers sont réglables comme `lettres_dir` (variables `CV_PDF_DIR` et `CV_SOURCES_DIR`, avec ces valeurs par défaut).
- Si le CV échoue, la lettre est quand même livrée, avec un message « CV non généré : <raison> ». Une panne du CV ne bloque jamais la lettre.
- Le fichier HTML enregistré doit retrouver `photoCV.jpg` dans `Sources\` : on utilise un chemin relatif, ou on intègre l'image en base64.

---

## Décisions prises par moi (à vérifier)

- Le rappel du change 1 s'accompagne du bouton « Je postule ».
- La vérification automatique de liens est plafonnée par run, et un blocage signifie « inconnu, on garde ».
- `javaw.exe` figure dans la liste des jeux.
- Catalogue de projets dans `liens.md`, au format `| description`.
- Le gabarit du CV reste local et hors git.

## Hors périmètre

- Contournement de l'anti-robot d'Indeed ou d'Adzuna.
- Mots-clés cachés pour les ATS.
- Réécriture libre du CV par le LLM.
- Report du bot pendant un jeu.
- Seuil d'âge par source.

## Mise en œuvre

Après approbation :
1. Écrire ce design dans `docs/superpowers/specs/2026-12-07-idees-six-changes-design.md`.
2. Lancer `/openspec-propose` six fois, dans l'ordre ci-dessus. Chaque change a sa proposal, son design, ses specs delta (`telegram-bot`, `daily-run`, `offer-filtering`, `draft-writing`, `application-documents`, `app-config`, `llm-scoring`…) et ses `tasks.md`.
3. Valider chaque change avec `openspec validate <nom>`.
4. L'implémentation se fera ensuite un change à la fois, sur demande.

## Vérification (à chaque change implémenté)

- Gate Python : `py -m ruff format --check .`, `py -m ruff check .`, `py -m mypy src`, `py -m pytest -q`.
- Si `web/` est touché : `npm run check`, `npm test`, `npm run build`.
- Réel :
  - change 2 : lancer `run --dry-run` avec un jeu ouvert ;
  - change 3 : cliquer « ⌛ Expirée » sur un digest ;
  - changes 5 et 6 : cliquer « Lettre + CV », ouvrir le PDF, vérifier qu'on sélectionne le texte et que l'ordre de copier-coller met le contenu avant la barre latérale ;
  - change 4 : générer trois lettres pour trois offres différentes et constater des projets variés.
