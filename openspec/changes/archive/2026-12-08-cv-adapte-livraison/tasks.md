# Tasks

## Lot 1 — Fichiers du CV

Skills : tdd-workflow, mutation-verified-testing. Premier pas bloquant : tests rouges de `ecrire_cv`.

- [x] 1.1 `tests/test_cv_fichiers.py` (dossiers `tmp_path`, `imprimer` simulé) : noms attendus, suffixe « (2) » quand le PDF ou le HTML existe, nom hostile assaini, dossier absent → erreur sans chemin, échec de `imprimer` → HTML gardé et erreur PDF renvoyée. Vérifier qu'ils échouent.
- [x] 1.2 `src/denicheur/cv/fichiers.py` jusqu'au vert ; mutation : `open(..., "wb")` à la place de `"xb"` → un test échoue.
- [x] 1.3 `config.py` : `Secrets.cv_sources_dir`, `cv_pdf_dir` ; `__main__._bot` : passage à `BotDeps` avec défauts ; tests `tests/test_config.py`.

## Lot 2 — Bot

Skills : tdd-workflow. Premier pas bloquant : test rouge de l'ordre des envois.

- [x] 2.1 `keyboard.py` : libellé « 📄 Lettre + CV » pour `d` et `t` ; tests `tests/test_keyboard.py`.
- [x] 2.2 `tests/test_bot.py` : lettre d'offre → ordre texte, PDF, DOCX, « ⏳ CV en cours… », PDF CV, HTML CV, accompagnement ; CV en échec (Ollama) → lettre livrée + « CV non généré » ; Edge absent → HTML seul + message ; gabarit absent → message. `tests/test_brouillons_entreprise.py` : même chose pour `t`, plafond compté une fois.
- [x] 2.3 `bot.py` `_livrer_cv` et branchement dans `_livrer` pour le type `lettre` ; messages dans `messages_fr.py` ; vérifier au vert.

## Lot 3 — Vérification

- [x] 3.1 Réel : « 📄 Lettre + CV » sur une offre de stage et sur une entreprise ; vérifier les fichiers dans `Sources` et `PDF\Par entreprise`, l'ouverture du HTML (photo visible) et du PDF dans Telegram.
- [x] 3.2 README : bouton « Lettre + CV », dossiers et variables `CV_SOURCES_DIR` / `CV_PDF_DIR`.
- [x] 3.3 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
