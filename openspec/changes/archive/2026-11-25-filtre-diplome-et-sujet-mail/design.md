## Context

`email_alertes._offre` appelle `piste_du_titre(o.titre)`. Les fixtures montrent que le sujet Jobtome est tantôt la requête (« Développeur Full Stack + IA / Paris - 18 postes vacants »), tantôt générique (« 17 nouvelles offres pour vous ») ; le sujet Indeed est l'intitulé de la première offre ; le sujet LinkedIn porte la requête de l'alerte (« …alerte Emploi pour Alternance… »). Le préfiltre lit `titre`, `piste`, `teletravail` ; il ne lit pas la description.

## Decisions

- `OffreMail` reçoit un champ `sujet` (défaut `""`), rempli par `analyser` depuis `msg["Subject"]` pour Jobtome et LinkedIn seulement. Le titre prime : `piste_dans(titre) or piste_dans(sujet) or AUTRE`. Alternative écartée : sujet pour Indeed, qui taguerait toutes les offres du mail d'après la première.
- Un sujet générique ne donne rien : seules les alertes dont la requête contient le contrat sont aidées. Une alerte Jobtome sans « stage » ni « alternance » dans sa requête reste inchangée.
- Détection du diplôme dans `src/denicheur/pipeline/diplome.py`, sur `norm(titre + " " + description)` : haut = `bac ?\+ ?[45]`, `master [12]`, `m[12]`, « niveau master », « ecole d'ingenieur », « diplome d'ingenieur » ; bas = `bac ?\+ ?[23]`, « licence ». Le mot « master » seul est exclu (Scrum Master, Master Data). Rejet si haut et pas bas. Alternative écartée : liste configurable dans `config/recherches.yaml`, inutile tant qu'il n'y a qu'une règle.
- Le rejet vaut aussi pour les alternances : c'est le niveau demandé par l'utilisateur, et « Bac+3 prime » protège les offres mixtes.
- Pas de rejet rétroactif : seules les offres insérées après le changement portent le motif.

## Risks / Trade-offs

- Les extraits (Adzuna, mails) peuvent omettre le niveau : l'offre passe, le scoring ou l'utilisateur tranche.
- « Bac+5 » pris dans un contexte non exigeant (« poursuite en Bac+5 possible ») rejette à tort ; accepté, un faux rejet reste visible dans le dashboard avec son motif.
- Hypothèse à confirmer : la phrase de l'utilisateur était coupée ; la règle retenue est « rejeter seulement quand aucun Bac+2, Bac+3 ou Licence n'apparaît ».
