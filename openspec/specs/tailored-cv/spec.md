# tailored-cv Specification

## Purpose
Produire, pour une offre ou une entreprise, un CV HTML et PDF adapté (accroche et projets mis en avant) à partir d'un gabarit local écrit par l'utilisateur, sans rien inventer et lisible par les ATS.

## Requirements

### Requirement: Local template with markers
Le CV SHALL être produit à partir d'un gabarit HTML local hors git, qui porte un repère d'accroche, un repère de ligne de recherche et des blocs de projet nommés. Tout contenu hors repères SHALL être recopié à l'identique. Un gabarit absent, sans un des repères ou avec moins de deux blocs de projet SHALL produire une erreur explicite en français, sans donnée personnelle.

#### Scenario: Fixed content preserved
- **WHEN** un CV est généré
- **THEN** le contact, la formation, les expériences et les compétences sont identiques à ceux du gabarit

#### Scenario: Missing marker
- **WHEN** le gabarit n'a pas de repère d'accroche
- **THEN** aucune génération n'a lieu et l'erreur nomme le repère manquant

### Requirement: Tailored hook and projects
Les deux projets SHALL être choisis par le programme parmi les blocs du gabarit présents au catalogue, selon la règle de choix des lettres, sans doublon. Pour la piste stage, l'accroche SHALL être un texte fixe validé par l'utilisateur, sans appel au modèle. Sinon, le modèle d'écriture SHALL recevoir l'offre (ou l'entreprise), le profil sans donnée personnelle et les deux projets retenus, et SHALL renvoyer seulement une accroche. L'accroche SHALL faire de 2 à 3 phrases, en français, et ne SHALL citer que des compétences présentes dans le profil. Le CV SHALL contenir exactement les deux blocs de projet retenus, le plus pertinent d'abord, et aucun autre.

#### Scenario: Offer-specific CV
- **WHEN** un CV est généré pour une offre Rust avec un gabarit qui contient un projet Rust et un projet React
- **THEN** le CV contient deux blocs de projet, le projet Rust en premier, et l'accroche du modèle

#### Scenario: Block outside the catalogue
- **WHEN** le gabarit contient un bloc dont le nom n'est pas au catalogue
- **THEN** ce bloc n'est jamais retenu

#### Scenario: Invalid answer
- **WHEN** la réponse du modèle n'est pas un JSON valide ou que l'accroche est hors bornes, deux fois de suite
- **THEN** le CV est produit avec l'accroche du gabarit et les mêmes projets

#### Scenario: Ollama unavailable
- **WHEN** Ollama ne répond pas
- **THEN** la génération échoue avec une erreur explicite et aucun fichier n'est produit

### Requirement: Search line by track
La ligne « Recherche de… » SHALL être fixée sans le modèle : stage pour une offre de piste stage, alternance pour une offre de piste alternance, et la piste de l'entreprise pour une candidature spontanée.

#### Scenario: Internship offer
- **WHEN** le CV est généré pour une offre de piste stage
- **THEN** la ligne annonce une recherche de stage

### Requirement: ATS-readable output
Le HTML produit SHALL placer le contenu principal (nom, ligne de recherche, accroche, expériences, projets) avant la barre latérale dans l'ordre du document, ne SHALL contenir aucun texte masqué, et le PDF SHALL contenir un texte sélectionnable. Toute valeur venant du modèle SHALL être échappée pour HTML.

#### Scenario: Reading order
- **WHEN** le texte du PDF est extrait
- **THEN** le nom et l'accroche apparaissent avant la section Contact

#### Scenario: HTML in model output
- **WHEN** l'accroche du modèle contient `<script>`
- **THEN** le CV affiche le texte échappé et ne contient aucune balise `<script>` ajoutée

#### Scenario: Sidebar first in template
- **WHEN** la barre latérale précède le contenu principal dans le gabarit
- **THEN** la génération est refusée avec une erreur qui l'explique

### Requirement: PDF rendering
Le PDF SHALL être produit localement par Microsoft Edge en mode headless, au format A4, sans en-tête ni pied de page du navigateur, avec les images du gabarit. Si Edge est introuvable ou échoue, le HTML SHALL rester disponible et l'échec SHALL être signalé en français.

#### Scenario: Edge missing
- **WHEN** Edge est introuvable
- **THEN** le HTML est produit et l'erreur indique que le PDF n'a pas pu être créé

### Requirement: No personal data to the model
Le prompt du CV SHALL NOT contenir le nom, l'adresse, le téléphone, l'e-mail, la date de naissance ni aucune URL du gabarit.

#### Scenario: Prompt content
- **WHEN** un CV est demandé
- **THEN** le prompt ne contient aucune ligne de la barre de contact du gabarit ni aucune URL

### Requirement: CV file names and folders
Le HTML du CV SHALL être écrit dans le dossier des sources de CV sous le nom `cv_<entreprise>.html`, et le PDF dans le dossier des CV par entreprise sous le nom `CV <nom du candidat> - <entreprise>.pdf`, le nom du candidat venant du fichier d'identité local. Les noms SHALL être assainis comme ceux des lettres. Un fichier existant SHALL ne jamais être écrasé : un suffixe « (2) », « (3) »… est ajouté. Les deux dossiers SHALL être réglables par l'environnement, avec les dossiers de l'utilisateur pour valeur par défaut.

#### Scenario: Files written
- **WHEN** un CV est généré pour l'entreprise « Valeo »
- **THEN** `cv_valeo.html` existe dans le dossier des sources et `CV <nom> - Valeo.pdf` dans le dossier par entreprise

#### Scenario: Existing CV kept
- **WHEN** `CV <nom> - Valeo.pdf` existe déjà
- **THEN** il reste intact et le nouveau PDF s'appelle `CV <nom> - Valeo (2).pdf`

#### Scenario: Hostile company name
- **WHEN** le nom d'entreprise contient `..\` ou des caractères interdits
- **THEN** les fichiers sont écrits dans leurs dossiers sous un nom sans séparateur ni caractère interdit

#### Scenario: Folder missing
- **WHEN** le dossier des sources de CV n'existe pas
- **THEN** aucun fichier de CV n'est écrit et l'échec est signalé sans chemin
