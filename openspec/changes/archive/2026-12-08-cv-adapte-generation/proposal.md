# Proposal

## Why

Pour chaque candidature, l'utilisateur demande aujourd'hui à Claude d'adapter son CV HTML : réécrire la phrase d'accroche et choisir les projets mis en avant selon l'offre (stage, alternance) ou l'entreprise démarchée. Douze variantes existent déjà à la main dans `Desktop\Matteo\CV\Sources`. Il veut automatiser ce travail en local, et que le CV passe les filtres ATS.

## What Changes

- Nouveau service de CV adapté, sans envoi ni Telegram (la livraison est le change `cv-adapte-livraison`) :
  - **Gabarit local** : une copie de son `cv.html`, rangée à côté de ses sources (hors git), avec trois repères : l'accroche, la ligne « Recherche de… », et un bloc par projet entouré de `<!-- projet:<nom> -->` … `<!-- /projet -->`. Tout le reste (contact, formation, expériences, compétences) est recopié tel quel.
  - **Projets choisis par le code** (`redaction/projets.py`, comme pour les lettres) : les deux blocs du gabarit dont les technologies recoupent le plus l'offre. Le modèle ne choisit pas : mesuré le 2026-12-08, il répétait les mêmes projets.
  - **Modèle local** (profil `llm.ecriture`, sortie JSON contrainte) : une accroche de 2 à 3 phrases, en français, qui reprend les mots de l'offre correspondant à des compétences réelles du profil.
  - **Validation** : accroche hors bornes ou JSON invalide → un second essai, puis l'accroche du gabarit.
  - **Ligne « Recherche de… »** fixée par le code selon la piste : stage, alternance, ou candidature spontanée (piste de l'entreprise).
  - **PDF** par Microsoft Edge en mode headless (`--print-to-pdf`), déjà installé : texte sélectionnable, sans en-tête ni pied de page. Edge absent → HTML seul et erreur explicite.
- **ATS** : le gabarit place le contenu principal avant la barre latérale dans le HTML, la mise en page à deux colonnes étant conservée en CSS ; titres de section standards ; aucun texte caché. Le service refuse un gabarit dont la barre latérale précède le contenu principal.

## Capabilities

### New Capabilities
- `tailored-cv`: génération d'un CV adapté à une offre ou une entreprise à partir d'un gabarit local, en HTML et PDF.

### Modified Capabilities

Aucune.

## Impact

- Nouveau paquet `src/denicheur/cv/` (`gabarit.py`, `service.py`, `pdf.py`) ; nouvelle entrée `cv` dans `config/recherches.yaml` (chemin du gabarit, chemin d'Edge facultatif) et `config.py`.
- Gabarit utilisateur `C:\Users\era92\Desktop\Matteo\CV\Sources\cv_modele.html` créé à partir de `cv.html` (étape manuelle guidée, hors git).
- Tests : `tests/test_cv_gabarit.py`, `tests/test_cv_service.py`, `tests/test_cv_pdf.py`, avec un gabarit fictif dans `tests/fixtures/cv_modele.html`.
- Aucune dépendance (Edge via `subprocess`).
