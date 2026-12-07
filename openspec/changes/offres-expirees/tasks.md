# Tasks

## Lot 1 — Vérification à la collecte

Skills : tdd-workflow, mutation-verified-testing. Premier pas bloquant : tests rouges de `verifier_liens`.

- [ ] 1.1 `tests/test_liens.py` avec `httpx.MockTransport` : 404 et 410 → `lien_expire` ; 200 avec « Cette offre n'est plus disponible » → `lien_expire` ; 200 normal → aucun motif ; 403, `ReadTimeout`, `ConnectError` → aucun motif ; lien `fr.indeed.com` ou `www.adzuna.fr` → aucune requête ; offre déjà rejetée → aucune requête ; plafond 2 avec 3 offres → 2 requêtes. Vérifier qu'ils échouent.
- [ ] 1.2 Créer `src/denicheur/pipeline/liens.py` ; vérifier au vert et qu'une mutation (retrait de la normalisation des accents, ou du suffixe de domaine) fait échouer un test.
- [ ] 1.3 Brancher dans `_collecter_sources` (client dans `Deps`, construit dans `__main__._run`) ; test dans `tests/test_pipeline.py` : une offre au lien 404 est insérée avec `lien_expire` et absente de `offres_a_notifier`.

## Lot 2 — Bouton « ⌛ Expirée »

Skills : tdd-workflow. Premier pas bloquant : test rouge de `marquer_expiree`.

- [ ] 2.1 `tests/test_tracking.py` : `marquer_expiree` sur offre sans suivi → motif + `ignoree` ; sur `candidature_envoyee` → motif, statut inchangé ; second appel → faux, base inchangée. Puis `db/repo.py` jusqu'au vert.
- [ ] 2.2 `keyboard.py` : action `o` dans `_DONNEE`, bouton dans `clavier_offre`, `clavier_expiree()` inerte ; tests `tests/test_keyboard.py`.
- [ ] 2.3 `bot.py` + `messages_fr.py` (`CB_EXPIREE`, `CB_DEJA_EXPIREE`) ; tests `tests/test_bot.py` (appui, double appui, offre inconnue, réponse et clavier).
- [ ] 2.4 Test de non-retour : après `marquer_expiree`, une collecte qui ramène la même offre ne l'insère pas.

## Lot 3 — Vérification

- [ ] 3.1 Réel : `py -m denicheur run --mode alternance --dry-run` → la sortie indique combien de liens ont été vérifiés/rejetés ; appuyer sur « ⌛ Expirée » sur une offre du digest et la voir dans « écartées » du dashboard.
- [ ] 3.2 Gate : `py -m ruff format --check .` · `py -m ruff check .` · `py -m mypy src` · `py -m pytest -q` ; puis `graphify update .`.

## Workflow follow-up

- Archiver le change après revue (`/openspec-archive-change`).
