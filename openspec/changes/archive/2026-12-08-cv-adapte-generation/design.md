# Design

## Context

- Sources de l'utilisateur : `C:\Users\era92\Desktop\Matteo\CV\Sources\cv*.html` (environ 450 lignes chacune, CSS inline, `.page` = `.sidebar` puis `.main` en flex, `@media print` et `@page` déjà présents, image `pfp_ronde.png` en chemin relatif). Les variantes diffèrent par la ligne `.job-title`, le `.profil-text` (accroche), les projets et parfois les compétences.
- Rédaction existante : `Redacteur._essai` (`redaction/service.py`) appelle Ollama `/api/chat` avec `llm.ecriture` ; erreurs `OllamaIndisponible`, `RedactionInvalide`.
- Catalogue `liens.md` et `choisir_projet(cible, catalogue)` (`redaction/projets.py`, change archivé `catalogue-projets`) : choix par recoupement des technologies, égalités départagées par la cible.
- Edge présent : `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`. Ni `weasyprint` ni `playwright`.

## Goals / Non-Goals

**Goals:** accroche et projets adaptés ; zéro invention ; ATS lisible ; sans dépendance.

**Non-Goals:** réordonner ou ajouter des compétences ; réécrire expériences ou formations ; mots-clés cachés ; envoi Telegram et rangement des fichiers (change suivant).

## Decisions

- **Repères en commentaires HTML** plutôt qu'un moteur de gabarit ou un parseur DOM : `<!-- accroche -->…<!-- /accroche -->`, `<!-- recherche -->…<!-- /recherche -->`, `<!-- projet:<nom> -->…<!-- /projet -->`. L'utilisateur garde son HTML lisible ; remplacement par expressions régulières ancrées sur ces commentaires. Le contenu entre repères du gabarit sert de repli.
- **Projets = blocs du gabarit**, nommés comme dans le catalogue. Choix en code : `choisir_projet` sur les projets du catalogue qui ont un bloc, puis une seconde fois sans le premier. Alternative écartée : choix par le modèle (biais mesuré). Il faut au moins deux blocs présents au catalogue, sinon erreur.
- **Sortie JSON contrainte** : `format` = schéma JSON (`accroche: str`) dans l'appel Ollama, mêmes `modele`, `temperature`, `num_ctx` que `llm.ecriture` ; validation pydantic ; bornes 200 à 600 caractères et 2 à 3 phrases. Réutilise `Redacteur._essai` refactoré en fonction partagée plutôt qu'un second client.
- **Profil envoyé** : `profile/profil.md` (déjà sans donnée personnelle). Le gabarit n'est jamais envoyé, seulement le nom et la description (catalogue) des deux projets retenus.
- **ATS** : le gabarit place `.main` avant `.sidebar` dans le HTML et les positionne en **grille CSS** (`.page{display:grid;grid-template-columns:35% 65%}`, `.sidebar{grid-column:1;grid-row:1}`, `.main{grid-column:2;grid-row:1}`), rendu identique. Mesuré avec Edge le 2026-12-08 : avec `order:-1` ou `flex-direction:row-reverse`, le texte du PDF commençait par la barre latérale. `lire_gabarit` contrôle l'ordre dans le HTML et les repères ; un test réel avec Edge contrôle l'ordre du texte.
- **PDF** : `msedge --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf=<pdf> <file:///html>` via `subprocess.run(timeout=60, creationflags=CREATE_NO_WINDOW)`, profil Edge temporaire (`--user-data-dir` dans un dossier temporaire). Le HTML doit être écrit à côté des images (dossier `Sources`) pour que les chemins relatifs marchent ; `imprimer_pdf(html: Path, pdf: Path)` prend donc des chemins. Chemin d'Edge : config `cv.edge`, sinon chemins standard, sinon `shutil.which("msedge")`.
- **API** : `generer_cv(cible, piste, texte_cible) -> CvGenere(html: str, projets: tuple[str, str], accroche_repli: bool)` ; `imprimer_pdf` séparé. Le change suivant écrit les fichiers et livre.

## Risks / Trade-offs

- [llama3.1:8b écrit une accroche plate] → bornes, consignes de `regles_ecriture.md`, et l'utilisateur relit avant d'envoyer ; repli sur l'accroche du gabarit.
- [Edge met à jour ses options headless] → erreur explicite, HTML disponible ; option `cv.edge` pour pointer un autre Chromium.
- [Gabarit qui diverge du CV générique] → c'est le fichier de l'utilisateur ; README explique les repères.
