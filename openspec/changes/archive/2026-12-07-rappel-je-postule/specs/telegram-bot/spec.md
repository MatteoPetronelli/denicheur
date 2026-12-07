# Spec Delta

## ADDED Requirements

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
