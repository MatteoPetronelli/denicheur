# Tasks

## Lot 1 — Gabarit

Skills : tdd-workflow, clean-code. Premier pas bloquant : gabarit fictif et tests rouges.

- [x] 1.1 `tests/fixtures/cv_modele.html` fictif (aucune donnée réelle) avec les repères et trois projets ; `tests/test_cv_gabarit.py` : lecture des noms de blocs projets, remplacement accroche/recherche/projets avec échappement, contenu hors repères identique octet pour octet, repère manquant → erreur nommée, moins de deux projets → erreur, barre latérale avant le contenu → erreur. Vérifier qu'ils échouent.
- [x] 1.2 `src/denicheur/cv/gabarit.py` jusqu'au vert ; mutation : retirer l'échappement → un test échoue.
- [x] 1.3 Config `cv` (`gabarit`, `edge` facultatif) dans `config.py` et `config/recherches.yaml` ; tests `tests/test_config.py`.

## Lot 2 — Modèle

Skills : tdd-workflow, prompt-engineering. Premier pas bloquant : tests rouges avec un faux transport Ollama.

- [x] 2.1 `tests/test_cv_service.py` (`httpx.MockTransport`) : deux projets choisis par le code (offre Rust → projet Rust en premier, sans doublon, bloc hors catalogue jamais retenu) ; réponse valide → accroche ; JSON invalide deux fois → accroche du gabarit ; accroche de 900 caractères → second essai ; `ConnectError` → `OllamaIndisponible` ; prompt sans URL, e-mail, téléphone ni nom du candidat ; ligne de recherche selon piste stage, alternance, entreprise.
- [x] 2.2 Extraire l'appel Ollama de `Redacteur._essai` en fonction partagée (options inchangées) ; les tests de `tests/test_redaction.py` restent verts.
- [x] 2.3 `src/denicheur/cv/service.py` (`generer_cv`) jusqu'au vert.

## Lot 3 — PDF

Skills : tdd-workflow. Premier pas bloquant : test rouge avec `subprocess.run` simulé.

- [x] 3.1 `tests/test_cv_pdf.py` : arguments Edge attendus (`--headless`, `--no-pdf-header-footer`, `--print-to-pdf`, profil temporaire), Edge introuvable → erreur française, code ≠ 0 ou délai → erreur, PDF absent après succès → erreur.
- [x] 3.2 `src/denicheur/cv/pdf.py` (`imprimer_pdf`) jusqu'au vert.
- [x] 3.3 Test d'intégration marqué `edge` (ignoré si Edge absent) : gabarit fictif → PDF, texte extrait avec `pypdf`, le nom fictif précède « Contact ».

## Lot 4 — Gabarit réel et vérification

- [x] 4.1 Avec l'utilisateur : créer `cv_modele.html` à partir de `cv.html` dans `Desktop\Matteo\CV\Sources` (repères, blocs de tous ses projets repris de ses variantes, `.main` avant `.sidebar`, en grille CSS) ; vérifier dans Edge que le rendu est identique à `cv.html`.
- [x] 4.2 README : section « CV adapté » (repères, ATS, Edge).
- [x] 4.3 Réel : script ponctuel ou test manuel qui génère un CV pour une offre stage et une offre alternance de la base ; ouvrir les PDF, sélectionner le texte, vérifier l'accroche et les projets.
- [x] 4.4 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver ce change avant d'implémenter `cv-adapte-livraison` (`/openspec-archive-change`).
