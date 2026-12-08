# telegram-bot Specification

## Purpose
Permettre d'agir sur les offres depuis Telegram (boutons et commandes) en ne servant que le chat autorisé et en ne traitant chaque mise à jour qu'une fois.

## Requirements

### Requirement: Authorized chat only
Le bot SHALL ignorer sans aucune réponse ni appel à l'API Telegram toute mise à jour (message ou appui sur bouton) dont le chat n'est pas `TELEGRAM_CHAT_ID`, et SHALL ne jamais écrire dans un autre chat.

#### Scenario: Foreign message
- **WHEN** un message arrive d'un chat différent du chat autorisé
- **THEN** aucune réponse n'est envoyée, aucune commande n'est exécutée et la base n'est pas modifiée

#### Scenario: Foreign button
- **WHEN** un appui sur bouton arrive d'un chat étranger
- **THEN** la base n'est pas modifiée

### Requirement: Each update handled once
Chaque `update_id` SHALL être traité une seule fois : le bot SHALL mémoriser le dernier traité (`dernier_update_id`), ignorer tout `update_id` inférieur ou égal et reprendre au suivant après un redémarrage.

#### Scenario: Duplicate update
- **WHEN** le même `update_id` est reçu deux fois
- **THEN** l'action n'est exécutée qu'une fois

#### Scenario: Restart
- **WHEN** le bot redémarre après avoir traité l'update 41
- **THEN** il demande les mises à jour à partir de 42

### Requirement: Resilient polling loop
La boucle SHALL supprimer le webhook une fois au démarrage, interroger Telegram en long polling, et SHALL continuer après une erreur réseau ou Telegram en attendant brièvement ; une erreur sur une mise à jour SHALL NOT empêcher de traiter les suivantes.

#### Scenario: Network error
- **WHEN** l'appel de récupération des mises à jour échoue
- **THEN** la boucle attend puis réessaie sans s'arrêter

#### Scenario: Failing update
- **WHEN** le traitement d'une mise à jour lève une erreur
- **THEN** la suivante est tout de même traitée et l'erreur est journalisée sans jeton

### Requirement: Offer buttons
Les boutons d'une offre SHALL agir ainsi : « Je postule » marque la candidature envoyée à la date du jour et remplace le clavier par « ✅ Envoyée » ; « Rappel » marque l'offre `interessante` ; « Ignorer » la marque `ignoree` ; « Brouillon » répond « ⏳ Rédaction… », génère un brouillon d'e-mail, l'enregistre et l'envoie dans Telegram avec un bouton « 📥 Créer le brouillon Gmail ». Chaque appui SHALL recevoir une réponse de prise en compte, y compris refusé ou répété.

#### Scenario: I apply
- **WHEN** l'utilisateur appuie sur « Je postule » d'une offre sans suivi
- **THEN** la candidature est `candidature_envoyee` avec `envoyee_le` du jour, le clavier affiche « ✅ Envoyée » et l'appui reçoit une réponse

#### Scenario: Pressed twice
- **WHEN** « Je postule » est pressé une seconde fois
- **THEN** la base ne change pas et l'appui reçoit une réponse indiquant que c'est déjà fait

#### Scenario: Refused transition
- **WHEN** « Je postule » est pressé sur une offre `ignoree`
- **THEN** la base ne change pas et l'appui reçoit une réponse expliquant le refus

#### Scenario: Unknown offer in button
- **WHEN** l'identifiant d'offre du bouton n'existe pas
- **THEN** l'appui reçoit une réponse d'erreur et la base ne change pas

#### Scenario: Draft requested
- **WHEN** l'utilisateur appuie sur « Brouillon » d'une offre
- **THEN** l'appui reçoit « ⏳ Rédaction… », un brouillon est enregistré, et un message contient le texte avec le bouton « 📥 Créer le brouillon Gmail »

#### Scenario: Draft on an ignored offer
- **WHEN** « Brouillon » est pressé sur une offre `ignoree`
- **THEN** aucun brouillon n'est généré et l'appui reçoit une réponse expliquant le refus

### Requirement: Malformed callback data
Une donnée de bouton inconnue ou mal formée SHALL recevoir une réponse neutre sans modifier la base ni lever d'erreur.

#### Scenario: Garbage callback
- **WHEN** la donnée du bouton vaut `zzz`
- **THEN** l'appui reçoit une réponse et la base ne change pas

### Requirement: Commands
Le bot SHALL répondre en français à `/aujourdhui` (offres notifiées du jour sans suivi), `/stage` et `/alternance` (meilleures offres notées non écartées de la piste), `/candidatures` (suivi en cours), `/relances` (candidatures à relancer), `/stats`, `/config` (paramètres non secrets) ; `/pause` et `/reprendre` SHALL fixer le paramètre `pause` à `1` ou `0`. Une commande inconnue SHALL recevoir la liste des commandes.

#### Scenario: Pause and resume
- **WHEN** l'utilisateur envoie `/pause` puis `/reprendre`
- **THEN** `pause` vaut `1` puis `0`, avec une confirmation à chaque fois

#### Scenario: Config hides secrets
- **WHEN** l'utilisateur envoie `/config`
- **THEN** la réponse ne contient ni jeton, ni clé, ni mot de passe, ni identifiant de chat

#### Scenario: Unknown command
- **WHEN** l'utilisateur envoie `/bidule`
- **THEN** la réponse liste les commandes disponibles

### Requirement: Safe message text
Tout texte issu d'une offre inséré dans une réponse SHALL être échappé pour le mode HTML de Telegram, et toute réponse SHALL tenir dans 4096 caractères.

#### Scenario: Hostile title
- **WHEN** un titre d'offre contient `<b>` et qu'il apparaît dans `/candidatures`
- **THEN** la réponse contient `&lt;b&gt;`

### Requirement: Gmail draft button
« 📥 Créer le brouillon Gmail » SHALL déposer le texte du brouillon dans les brouillons Gmail sans la ligne « Éléments du profil utilisés » ni les notes de contrôle, marquer le brouillon comme déposé, et répondre en français. Un brouillon déjà déposé SHALL ne l'être qu'une fois ; une défaillance IMAP SHALL produire un message sans secret et laisser le brouillon non déposé.

#### Scenario: Draft created
- **WHEN** l'utilisateur appuie sur « 📥 Créer le brouillon Gmail » d'un brouillon non déposé
- **THEN** un seul brouillon est ajouté dans Gmail, le brouillon est marqué déposé et l'appui reçoit une réponse de confirmation

#### Scenario: Pressed twice
- **WHEN** le même bouton est pressé une seconde fois
- **THEN** aucun second brouillon n'est ajouté et l'appui indique que c'est déjà fait

#### Scenario: Gmail unavailable
- **WHEN** l'ajout IMAP échoue
- **THEN** la réponse est un message d'échec sans identifiant ni mot de passe et le brouillon reste non déposé

#### Scenario: Unknown draft
- **WHEN** l'identifiant du brouillon n'existe pas
- **THEN** l'appui reçoit une réponse d'erreur et rien n'est ajouté dans Gmail

### Requirement: Follow-up button
« ✉️ Relance » SHALL générer un brouillon de relance pour la candidature, l'enregistrer et l'envoyer avec le bouton « 📥 Créer le brouillon Gmail ». Une seule relance SHALL être possible par candidature : une seconde demande reçoit un refus en français sans nouvel appel au modèle.

#### Scenario: First follow-up
- **WHEN** l'utilisateur appuie sur « ✉️ Relance » d'une candidature envoyée
- **THEN** un brouillon de relance est enregistré et envoyé avec le bouton Gmail

#### Scenario: Second follow-up refused
- **WHEN** « ✉️ Relance » est pressé de nouveau pour la même candidature
- **THEN** l'appui reçoit un refus, aucun appel au modèle n'a lieu et aucun brouillon n'est ajouté

### Requirement: Letter button
« 📄 Lettre PDF » SHALL générer une lettre de 250 à 300 mots, l'enregistrer comme brouillon `lettre` et écrire un PDF et un DOCX dans le dossier des lettres, puis envoyer le texte relu, les deux fichiers et le message d'accompagnement avec le bouton Gmail. Le dépôt Gmail d'une lettre SHALL joindre le PDF.

#### Scenario: Letter generated
- **WHEN** l'utilisateur appuie sur « 📄 Lettre PDF » d'une offre
- **THEN** l'appui reçoit « ⏳ Rédaction… », un brouillon `lettre` est enregistré et le PDF et le DOCX sont écrits
- **AND** le chat reçoit d'abord le texte relu avec sa ligne « Éléments du profil utilisés » (absente des fichiers), puis les deux fichiers, puis le message d'accompagnement avec le bouton Gmail

#### Scenario: Gmail draft with attachment
- **WHEN** l'utilisateur appuie sur « 📥 Créer le brouillon Gmail » d'un brouillon de lettre
- **THEN** un seul brouillon Gmail est créé, avec le PDF en pièce jointe et le message d'accompagnement en corps

#### Scenario: Ignored offer
- **WHEN** « 📄 Lettre PDF » est pressé sur une offre `ignoree`
- **THEN** aucun appel au modèle n'a lieu et aucun fichier n'est écrit

#### Scenario: Files cannot be written
- **WHEN** l'écriture des fichiers échoue
- **THEN** l'utilisateur reçoit un message d'échec sans chemin ni donnée personnelle, aucun brouillon n'est enregistré et le bot continue de répondre

### Requirement: Writing failures stay contained
Une défaillance de la rédaction (Ollama arrêté, délai dépassé, fichier de profil absent) SHALL produire un message en français sans détail interne, ne SHALL enregistrer aucun brouillon et ne SHALL pas interrompre la boucle de polling.

#### Scenario: Ollama stopped
- **WHEN** « Brouillon » est pressé alors qu'Ollama est arrêté
- **THEN** l'utilisateur reçoit un message d'échec et le bot continue de répondre aux appuis suivants

### Requirement: Company message and buttons
Le message d'une entreprise SHALL afficher en français son nom, son activité, sa commune, sa distance et son lien de candidature spontanée s'il existe, avec quatre boutons : « ✉️ Brouillon spontané » (`s:<id>`), « 📄 Lettre PDF » (`t:<id>`), « ✅ Envoyée » (`e:<id>`) et « ❌ Ignorer » (`i:<id>`). Chaque appui SHALL recevoir une réponse de prise en compte, y compris refusé ou répété, et l'identifiant ne SHALL accepter que des chiffres.

#### Scenario: Company message
- **WHEN** une entreprise est envoyée
- **THEN** le message contient son nom, son activité et sa commune, avec les quatre boutons

#### Scenario: Open offer at the same company
- **WHEN** une offre non rejetée porte le SIRET de l'entreprise
- **THEN** le message ajoute « 📌 Offre ouverte aussi : » suivi du titre de l'offre, échappé pour HTML

#### Scenario: Sent
- **WHEN** l'utilisateur appuie sur « ✅ Envoyée »
- **THEN** l'entreprise est contactée, le clavier devient « ✅ Envoyée » inerte et l'appui reçoit une réponse

#### Scenario: Pressed twice
- **WHEN** « ✅ Envoyée » ou « ❌ Ignorer » est pressé une seconde fois
- **THEN** la base ne change pas et l'appui reçoit une réponse indiquant que c'est déjà fait

#### Scenario: Unknown company in button
- **WHEN** l'identifiant d'entreprise du bouton n'existe pas
- **THEN** l'appui reçoit une réponse d'erreur et la base ne change pas

### Requirement: Company draft buttons
« ✉️ Brouillon spontané » SHALL répondre « ⏳ Rédaction… », générer un message `spontanee`, l'enregistrer et l'envoyer avec le bouton « 📥 Créer le brouillon Gmail ». « 📄 Lettre PDF » SHALL générer une lettre `lettre`, écrire le PDF et le DOCX dans le dossier des lettres, puis envoyer le texte relu, les deux fichiers et le message d'accompagnement avec le même bouton Gmail.

#### Scenario: Message draft
- **WHEN** l'utilisateur appuie sur « ✉️ Brouillon spontané » d'une entreprise
- **THEN** un brouillon `spontanee` est enregistré et envoyé avec le bouton « 📥 Créer le brouillon Gmail »

#### Scenario: Letter draft
- **WHEN** l'utilisateur appuie sur « 📄 Lettre PDF » d'une entreprise
- **THEN** un brouillon `lettre` est enregistré, un PDF et un DOCX existent dans le dossier des lettres et sont envoyés dans Telegram, avec le message d'accompagnement

### Requirement: Company draft refusals and Gmail deposit
Une entreprise écartée, contactée ou au plafond du jour SHALL recevoir une réponse expliquant le refus, sans appel au modèle. Le dépôt Gmail d'un brouillon d'entreprise SHALL créer un brouillon sans destinataire, avec le PDF joint pour une lettre.

#### Scenario: Daily cap reached
- **WHEN** le seizième brouillon d'entreprise du jour est demandé
- **THEN** l'appui reçoit une réponse expliquant que le plafond du jour est atteint et le modèle n'est pas appelé

#### Scenario: Ignored company
- **WHEN** « ✉️ Brouillon spontané » est pressé sur une entreprise écartée
- **THEN** aucun brouillon n'est généré et l'appui reçoit une réponse expliquant le refus

#### Scenario: Gmail deposit of a company draft
- **WHEN** l'utilisateur appuie sur « 📥 Créer le brouillon Gmail » d'un brouillon d'entreprise
- **THEN** un brouillon « Candidature spontanée : <entreprise> » sans destinataire est déposé, avec le PDF joint pour une lettre

### Requirement: Apply reminder after a draft
Le message Telegram qui porte le bouton « 📥 Créer le brouillon Gmail » d'un brouillon d'e-mail, d'une lettre d'offre, d'un brouillon spontané ou d'une lettre d'entreprise SHALL se terminer par une ligne de rappel en français invitant à cliquer sur le bouton de suivi une fois la candidature envoyée, et SHALL porter ce bouton de suivi : « ✅ Je postule » (`p:<offre_id>`) pour une offre, « ✅ Envoyée » (`e:<entreprise_id>`) pour une entreprise. Ce bouton SHALL agir comme celui du message de l'offre ou de l'entreprise. Un brouillon de relance SHALL NOT porter ni rappel ni bouton de suivi. Le rappel SHALL NOT apparaître dans le corps déposé dans Gmail.

#### Scenario: Letter for an offer
- **WHEN** une lettre d'offre est livrée dans Telegram
- **THEN** le message d'accompagnement se termine par la ligne de rappel et porte « 📥 Créer le brouillon Gmail » et « ✅ Je postule »

#### Scenario: Email draft for an offer
- **WHEN** un brouillon d'e-mail d'offre est livré
- **THEN** le message du brouillon se termine par la ligne de rappel et porte « 📥 Créer le brouillon Gmail » et « ✅ Je postule »

#### Scenario: Company draft
- **WHEN** un brouillon spontané ou une lettre d'entreprise est livré
- **THEN** le message se termine par la ligne de rappel nommant « ✅ Envoyée » et porte ce bouton

#### Scenario: Apply from the reminder
- **WHEN** l'utilisateur appuie sur « ✅ Je postule » du message de rappel
- **THEN** la candidature devient `candidature_envoyee` avec `envoyee_le` du jour et le clavier de ce message devient « ✅ Envoyée »

#### Scenario: Gmail deposit keeps the apply button
- **WHEN** l'utilisateur appuie sur « 📥 Créer le brouillon Gmail » du message de rappel
- **THEN** le clavier devient « ✅ Brouillon Gmail créé » suivi du bouton de suivi encore actif

#### Scenario: Follow-up draft
- **WHEN** un brouillon de relance est livré
- **THEN** le message ne contient ni ligne de rappel ni bouton de suivi

#### Scenario: Gmail body unchanged
- **WHEN** une lettre est déposée dans Gmail
- **THEN** le corps du brouillon Gmail ne contient pas la ligne de rappel

### Requirement: Expired offer button
Le clavier d'une offre SHALL porter « ⌛ Expirée » (`o:<offre_id>`). Un appui SHALL poser le motif `lien_expire` sur l'offre, SHALL passer sa candidature à `ignoree` si elle n'existe pas ou est `interessante`, SHALL laisser intact un suivi plus avancé, SHALL répondre en français et SHALL remplacer le clavier par « ⌛ Marquée expirée » inerte. Un second appui SHALL ne rien changer et répondre que c'est déjà fait.

#### Scenario: New offer marked expired
- **WHEN** l'utilisateur appuie sur « ⌛ Expirée » d'une offre sans suivi
- **THEN** l'offre a le motif `lien_expire`, sa candidature est `ignoree`, le clavier devient « ⌛ Marquée expirée » et l'appui reçoit une réponse

#### Scenario: Already applied
- **WHEN** « ⌛ Expirée » est pressé sur une offre `candidature_envoyee`
- **THEN** l'offre a le motif `lien_expire` et la candidature reste `candidature_envoyee`

#### Scenario: Pressed twice
- **WHEN** « ⌛ Expirée » est pressé une seconde fois
- **THEN** la base ne change pas et l'appui indique que c'est déjà fait

#### Scenario: Reposted offer
- **WHEN** une collecte ultérieure ramène la même offre (même URL, ou même entreprise, titre et commune)
- **THEN** elle n'est pas réinsérée et n'apparaît pas dans le digest

### Requirement: Letter and CV button
Le bouton de lettre d'une offre (`d:<id>`) et d'une entreprise (`t:<id>`) SHALL s'intituler « 📄 Lettre + CV ». Après la génération et l'envoi des fichiers de la lettre, le bot SHALL générer le CV adapté à la même cible, écrire ses fichiers, puis envoyer le PDF et le HTML du CV avant le message d'accompagnement. Le plafond quotidien des brouillons d'entreprise SHALL rester compté par lettre, CV compris.

#### Scenario: Letter and CV delivered
- **WHEN** l'utilisateur appuie sur « 📄 Lettre + CV » d'une offre
- **THEN** le chat reçoit dans l'ordre : le texte relu, le PDF et le DOCX de la lettre, le PDF et le HTML du CV, puis le message d'accompagnement avec ses boutons

#### Scenario: Company letter and CV
- **WHEN** l'utilisateur appuie sur « 📄 Lettre + CV » d'une entreprise
- **THEN** le CV est généré pour cette entreprise avec la ligne de recherche de sa piste, et livré de la même façon

### Requirement: CV failure never blocks the letter
Si la génération ou l'écriture du CV échoue, la lettre SHALL être enregistrée et livrée normalement, et le chat SHALL recevoir un message « CV non généré : <raison> » en français, sans chemin, sans URL et sans donnée personnelle. Si seul le PDF échoue, le HTML SHALL être livré.

#### Scenario: Ollama fails on the CV
- **WHEN** la lettre est générée puis l'appel au modèle pour le CV échoue
- **THEN** la lettre, ses fichiers et le message d'accompagnement sont livrés, avec un message « CV non généré »

#### Scenario: Edge missing
- **WHEN** Edge est introuvable
- **THEN** le HTML du CV est livré et un message indique que le PDF n'a pas pu être créé

#### Scenario: Missing template
- **WHEN** le gabarit du CV est absent
- **THEN** la lettre est livrée et le message « CV non généré » indique que le gabarit manque
