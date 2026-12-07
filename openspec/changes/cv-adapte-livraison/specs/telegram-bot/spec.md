# Spec Delta

## ADDED Requirements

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
