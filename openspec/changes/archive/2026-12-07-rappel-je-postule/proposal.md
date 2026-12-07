# Proposal

## Why

Après une lettre ou un brouillon, rien ne rappelle de cliquer « ✅ Je postule ». Le suivi ne démarre pas (pas de date d'envoi, pas de rappel J+7), et l'offre peut revenir comme si elle était nouvelle. Le bouton « Je postule » n'est que sur le message de l'offre, souvent loin au-dessus dans le chat.

## What Changes

- Le message Telegram qui porte le bouton Gmail après une rédaction (lettre : message d'accompagnement ; brouillon d'e-mail : le texte du brouillon) se termine par une ligne de rappel : « 👉 Une fois la candidature envoyée, clique sur ✅ Je postule pour démarrer le suivi. » Pour une entreprise, le bouton nommé est « ✅ Envoyée ».
- Ce même message porte, à côté de « 📥 Créer le brouillon Gmail », le bouton « ✅ Je postule » de l'offre (ou « ✅ Envoyée » de l'entreprise). Il agit exactement comme le bouton du message de l'offre.
- Après le dépôt Gmail, le clavier garde le bouton « Je postule » / « Envoyée » à côté de « ✅ Brouillon Gmail créé ».
- Une relance ne reçoit ni rappel ni bouton : la candidature est déjà envoyée.
- Le corps du brouillon Gmail ne change pas : le rappel n'existe que dans Telegram.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `telegram-bot`: rappel et bouton de suivi sur le message qui accompagne un brouillon ou une lettre.

## Impact

- `src/denicheur/messages_fr.py` (ligne de rappel), `src/denicheur/telegram/keyboard.py` (claviers combinés), `src/denicheur/telegram/bot.py` (`_livrer`, `_deposer`).
- Tests : `tests/test_keyboard.py`, `tests/test_bot.py`, `tests/test_brouillons_entreprise.py`.
- Aucune migration, aucune dépendance.
