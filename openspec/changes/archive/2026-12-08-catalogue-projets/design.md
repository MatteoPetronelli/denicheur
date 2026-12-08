# Design

## Context

- `lire_liens` lisait `projet <mot>: <url>` ; `_lignes_liens` ajoute le lien de chaque nom trouvé dans le corps. Les PDF sont re-rendus au dépôt Gmail depuis le texte stocké : le lien doit se déduire du texte.
- Le digest affiche « Projet à citer » d'après le score enregistré.
- Essai du 2026-12-08 : le choix par `llama3.1:8b` restait très biaisé (5 offres sur 7 vers le même projet), ou vide quand le prompt l'y autorisait.

## Goals / Non-Goals

**Goals:** choix varié et lié à la technologie de l'offre ; Telegram et la lettre annoncent le même projet.

**Non-Goals:** compréhension sémantique de l'offre ; rotation mémorisée en base ; génération des descriptions.

## Decisions

- **Catalogue = `liens.md`** : nom, URL, description. La partie avant « ; » sert de mots-clés ; l'utilisateur ajuste le choix en l'éditant.
- **`choisir_projet(cible, catalogue)`** (`redaction/projets.py`) : recoupement de mots normalisés (3 lettres et plus, plus `ia`, `ai`, `c#`, `go` ; mots génériques écartés). Alternative écartée : choix par le modèle (biais mesuré). La prose après « ; » est ignorée : ses mots communs (« data ») ramenaient toujours le même projet.
- **Égalités** : départagées par `zlib.crc32` du texte de la cible ; les activités d'entreprise (4 libellés NAF) ne ressemblent à aucun projet.
- **`projet_pour_offre`** : même texte à la notation et à la rédaction, donc même choix.
- **Prompt de notation** : demande une chaîne vide pour `projet_a_citer` (le schéma et la colonne restent).

## Risks / Trade-offs

- [Annonces Adzuna tronquées, sans technologie] → choix varié mais sans pertinence particulière ; accepté.
- [Un synonyme n'est pas reconnu (« agent » / « agents »)] → ajouter le mot à la partie technologies.
- [Le rédacteur paraphrase le nom → pas de lien] → consigne « désigne-le par ce nom exact ».
