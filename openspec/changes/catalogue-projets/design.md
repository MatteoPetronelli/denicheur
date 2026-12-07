# Design

## Context

- `lire_liens` (`redaction/documents.py`) lit `projet <mot>: <url>` en `(mot en minuscules, url)` ; `_lignes_liens` ajoute le lien de chaque mot trouvé (sous-chaîne, sensible aux accents) dans le corps.
- Le prompt de notation (`scoring/prompts.py`) injecte `profil.md` et demande `projet_a_citer` « dans la liste des projets du profil » : quatre projets, JO Paris et assistant boursier en tête.
- La rédaction d'offre reçoit `Projet à citer : <score.projet_a_citer>` ; celle d'entreprise reçoit la consigne « choisis le projet du profil le plus proche ».
- Les PDF sont re-rendus au dépôt Gmail à partir du texte stocké : le lien doit donc pouvoir se déduire du texte, sans colonne nouvelle.

## Goals / Non-Goals

**Goals:** le modèle connaît tous les projets ; le choix est validé ; le lien suit le projet cité.

**Non-Goals:** rotation forcée des projets, mémorisation du projet par brouillon (migration), génération automatique des descriptions.

## Decisions

- **Catalogue = `liens.md`**, pas un nouveau fichier : une seule source pour nom, URL, description. `Projet(nom, url, description)` remplace le tuple ; le nom garde sa casse d'origine.
- **URL jamais dans un prompt** : le prompt reçoit `- <nom> : <description>`.
- **`choisir_projet(proposition, texte_cible, catalogue) -> Projet | None`** dans `redaction/projets.py`, appelé par `Redacteur` pour l'offre (`proposition = score.projet_a_citer`, texte = titre + description) et pour l'entreprise (`proposition = None`, texte = nom + activité). Mots significatifs : normalisation existante (minuscules, sans accents), mots de 3 lettres et plus hors petite liste de mots vides. Déterministe et testable sans LLM.
- **Lien** : `_lignes_liens` compare les noms normalisés (sans accents) au corps normalisé. On garde la déduction depuis le texte pour que le dépôt Gmail reste identique.
- **Prompt de notation stable** : le catalogue est lu une fois (`@cache`, comme `system_scoring`), dans l'ordre du fichier.

## Risks / Trade-offs

- [Le rédacteur paraphrase le nom (« mon appli JO ») → pas de lien] → consigne « cite-le par son nom exact » ; ligne « Éléments du profil utilisés » pour vérifier ; accepté.
- [Descriptions vides → repli sur l'ordre du fichier] → tâche de remplissage du catalogue par l'utilisateur avant la vérification réelle.
- [Les scores en cache gardent l'ancien nom] → résolus à la rédaction.
