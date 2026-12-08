# Proposal

## Why

Le change `cv-adapte-generation` sait produire un CV adapté, mais l'utilisateur doit l'obtenir là où il travaille : dans Telegram, au moment où il demande la lettre, et rangé dans ses dossiers de CV habituels.

## What Changes

- Le bouton « 📄 Lettre PDF » d'une offre et d'une entreprise devient **« 📄 Lettre + CV »**. Après la lettre (inchangée), le bot génère le CV adapté.
- Le HTML est écrit dans `C:\Users\era92\Desktop\Matteo\CV\Sources\cv_<entreprise>.html`, le PDF dans `C:\Users\era92\Desktop\Matteo\CV\PDF\Par entreprise\CV <nom du candidat> - <entreprise>.pdf`. Aucun fichier existant n'est écrasé (suffixe « (2) », « (3) »…). Dossiers réglables par `CV_SOURCES_DIR` et `CV_PDF_DIR`.
- Telegram reçoit, après les fichiers de la lettre, le PDF et le HTML du CV, puis le message d'accompagnement (avec le rappel de `rappel-je-postule`).
- Un échec du CV ne bloque jamais la lettre : la lettre est livrée, suivie d'un message « CV non généré : <raison> » sans chemin ni donnée personnelle. Sans PDF (Edge absent), le HTML est quand même livré.
- Plafond inchangé : 15 brouillons d'entreprise par jour, CV compris.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities
- `telegram-bot`: bouton « 📄 Lettre + CV » et livraison du CV.
- `tailored-cv`: noms et dossiers des fichiers du CV.

## Impact

- `src/denicheur/telegram/keyboard.py` (libellés), `src/denicheur/telegram/bot.py` (`_livrer`, `BotDeps`), `src/denicheur/__main__.py` (`_bot` : dossiers CV), `src/denicheur/config.py` (`Secrets.cv_sources_dir`, `cv_pdf_dir`), `src/denicheur/cv/fichiers.py` (écriture sans écrasement), `messages_fr.py`.
- Tests : `tests/test_bot.py`, `tests/test_brouillons_entreprise.py`, `tests/test_keyboard.py`, nouveau `tests/test_cv_fichiers.py`.
- Dépend de `cv-adapte-generation` (archivé avant) et de `rappel-je-postule`.
- Hors périmètre : joindre le CV au brouillon Gmail (le brouillon garde la lettre seule).
