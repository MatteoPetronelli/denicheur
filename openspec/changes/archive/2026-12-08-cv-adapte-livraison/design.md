# Design

## Context

- `_livrer` (`telegram/bot.py`) écrit la lettre (`ecrire_lettre`), enregistre le brouillon, envoie texte, PDF, DOCX puis l'accompagnement. `BotDeps` porte `dossier_lettres`, `chemin_liens`, `redacteur`. `_bot` (`__main__.py`) lit `secrets.lettres_dir`.
- `cv-adapte-generation` fournit `generer_cv(...) -> CvGenere` et `imprimer_pdf(html_path, pdf_path)` ; le HTML doit être écrit dans le dossier des sources (images relatives) avant l'impression.
- `nom_fichier` (`redaction/documents.py`) assainit les noms d'entreprise ; `ecrire_lettre` montre le motif « `open(..., "xb")` + suffixe ».

## Goals / Non-Goals

**Goals:** un clic pour lettre et CV ; fichiers rangés comme aujourd'hui à la main ; lettre jamais pénalisée.

**Non-Goals:** CV joint au brouillon Gmail ; bouton CV seul ; CV pour l'e-mail simple (« ✍️ Brouillon »).

## Decisions

- **Étape CV après l'envoi des fichiers de la lettre, avant l'accompagnement** : l'utilisateur lit la lettre pendant que le CV se génère (30 à 60 s de plus) ; l'accompagnement et ses boutons arrivent en dernier, comme aujourd'hui. Un message « ⏳ CV en cours… » est envoyé entre les deux.
- **`cv/fichiers.py` `ecrire_cv(html, entreprise, nom, dossier_sources, dossier_pdf, imprimer)`** : choisit un suffixe libre pour les deux noms ensemble, écrit le HTML (`xb`), appelle `imprimer` vers le PDF ; renvoie `(html_path, pdf_path | None, erreur_pdf | None)`. `slug` du HTML : `nom_fichier` en minuscules, espaces → `_`, comme ses fichiers existants (`cv_ge_healthcare.html`).
- **Nom du candidat** : `identite.nom` (déjà lu pour la lettre), jamais codé en dur.
- **Dossiers** : `Secrets.cv_sources_dir` / `cv_pdf_dir` (`CV_SOURCES_DIR`, `CV_PDF_DIR`), défauts `~/Desktop/Matteo/CV/Sources` et `~/Desktop/Matteo/CV/PDF/Par entreprise` ; passés à `BotDeps`.
- **Erreurs** : toute exception du CV (`ErreurCv`, `OllamaIndisponible`, `OSError`) est attrapée dans une fonction `_livrer_cv`, journalisée sans contenu, traduite en message fixe ; la lettre est déjà enregistrée et envoyée.
- **Ollama** : l'appel CV passe dans le même `ollama_actif` que la lettre (pas de redémarrage entre les deux).

## Risks / Trade-offs

- [Temps total lettre + CV jusqu'à 2 min, la boucle du bot bloque] → comportement déjà accepté pour la lettre ; message d'attente.
- [Le gabarit sert aussi le CV générique] → les fichiers générés ne touchent jamais `cv.html` ni `cv_modele.html` (noms `cv_<entreprise>`, refus d'écraser).
