# Tasks

## Lot 1 — Rappel et bouton de suivi

Skills : tdd-workflow. Premier pas bloquant : tests rouges des claviers.

- [x] 1.1 `tests/test_keyboard.py` : `clavier_brouillon(7, "p:3")` contient `g:7` et `p:3` ; `clavier_brouillon(7, None)` ne contient que `g:7` ; `clavier_depose("e:4")` contient `noop` et `e:4`. Vérifier qu'ils échouent, puis adapter `telegram/keyboard.py` (paramètre `suivi`, défaut `None`) jusqu'au vert.
- [x] 1.2 `messages_fr.py` : `rappel_suivi(entreprise)` (« ✅ Je postule » ou « ✅ Envoyée »), test du texte et de la limite Telegram avec un brouillon de longueur maximale ; vérifier `py -m pytest tests/test_messages_entreprises.py -q` et le nouveau test.
- [x] 1.3 `bot.py` `_livrer` : ajouter le rappel et le bouton de suivi pour `email`, `lettre`, `spontanee` ; rien pour `relance`. Tests dans `tests/test_bot.py` et `tests/test_brouillons_entreprise.py` (lettre d'offre, e-mail d'offre, lettre d'entreprise, relance sans rappel) ; vérifier qu'ils échouent avant le code.
- [x] 1.4 `bot.py` `_deposer` : clavier `clavier_depose(suivi)` ; test « dépôt Gmail garde le bouton de suivi » et « corps Gmail sans rappel » ; vérifier au vert.
- [x] 1.5 Test d'intégration du bot : appui `p` depuis le message de rappel → `candidature_envoyee`, `envoyee_le` du jour, clavier « ✅ Envoyée ».

## Lot 2 — Vérification

- [x] 2.1 Réel : demander une lettre sur une offre du digest, vérifier la ligne et les deux boutons, créer le brouillon Gmail, puis cliquer « ✅ Je postule » et voir le statut dans le dashboard.
- [x] 2.2 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
