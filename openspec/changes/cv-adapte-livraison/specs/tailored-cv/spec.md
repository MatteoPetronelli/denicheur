# Spec Delta

## ADDED Requirements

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
