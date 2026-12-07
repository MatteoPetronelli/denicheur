# Design

## Context

- Sources de l'utilisateur : `C:\Users\era92\Desktop\Matteo\CV\Sources\cv*.html` (environ 450 lignes chacune, CSS inline, `.page` = `.sidebar` puis `.main` en flex, `@media print` et `@page` déjà présents, image `pfp_ronde.png` en chemin relatif). Les variantes diffèrent par la ligne `.job-title`, le `.profil-text` (accroche), les projets et parfois les compétences.
- Rédaction existante : `Redacteur._essai` (`redaction/service.py`) appelle Ollama `/api/chat` avec `llm.ecriture` ; erreurs `OllamaIndisponible`, `RedactionInvalide`.
- Catalogue et `choisir_projet` : change `catalogue-projets` (prérequis).
- Edge présent : `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`. Ni `weasyprint` ni `playwright`.

## Goals / Non-Goals

**Goals:** accroche et projets adaptés ; zéro invention ; ATS lisible ; sans dépendance.

**Non-Goals:** réordonner ou ajouter des compétences ; réécrire expériences ou formations ; mots-clés cachés ; envoi Telegram et rangement des fichiers (change suivant).

## Decisions

- **Repères en commentaires HTML** plutôt qu'un moteur de gabarit ou un parseur DOM : `<!-- accroche -->…<!-- /accroche -->`, `<!-- recherche -->…<!-- /recherche -->`, `<!-- projet:<nom> -->…<!-- /projet -->`. L'utilisateur garde son HTML lisible ; remplacement par expressions régulières ancrées sur ces commentaires. Le contenu entre repères du gabarit sert de repli.
- **Projets = blocs du gabarit**, nommés comme dans le catalogue `liens.md`. Le modèle voit pour chaque bloc son nom et son texte (balises retirées, URL retirées). Repli : `choisir_projet` restreint aux noms du gabarit.
- **Sortie JSON contrainte** : `format` = schéma JSON (`accroche: str`, `projets: [str, str]`) dans l'appel Ollama, mêmes `modele`, `temperature`, `num_ctx` que `llm.ecriture` ; validation pydantic ; bornes 200 à 600 caractères et 2 à 3 phrases. Réutilise `Redacteur._essai` refactoré en fonction partagée plutôt qu'un second client.
- **Profil envoyé** : `profile/profil.md` (déjà sans donnée personnelle). Le gabarit n'est jamais envoyé, seulement les textes des blocs projets nettoyés.
- **ATS** : l'utilisateur place `.main` avant `.sidebar` dans son gabarit et ajoute `.sidebar { order: -1 }` (rendu identique). `verifier_gabarit` contrôle l'ordre (`class="main"` avant `class="sidebar"`) et les repères.
- **PDF** : `msedge --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf=<pdf> <file:///html>` via `subprocess.run(timeout=60, creationflags=CREATE_NO_WINDOW)`, profil Edge temporaire (`--user-data-dir` dans un dossier temporaire). Le HTML doit être écrit à côté des images (dossier `Sources`) pour que les chemins relatifs marchent ; `imprimer_pdf(html: Path, pdf: Path)` prend donc des chemins. Chemin d'Edge : config `cv.edge`, sinon chemins standard, sinon `shutil.which("msedge")`.
- **API** : `generer_cv(cible, piste, texte_cible, projet_propose) -> CvGenere(html: str, projets: tuple[str, str], accroche_repli: bool)` ; `imprimer_pdf` séparé. Le change suivant écrit les fichiers et livre.

## Risks / Trade-offs

- [llama3.1:8b écrit une accroche plate] → bornes, consignes de `regles_ecriture.md`, et l'utilisateur relit avant d'envoyer ; repli sur l'accroche du gabarit.
- [Edge met à jour ses options headless] → erreur explicite, HTML disponible ; option `cv.edge` pour pointer un autre Chromium.
- [Gabarit qui diverge du CV générique] → c'est le fichier de l'utilisateur ; README explique les repères.
