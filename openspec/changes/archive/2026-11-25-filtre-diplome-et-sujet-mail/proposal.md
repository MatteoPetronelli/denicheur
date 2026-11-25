## Why

Les alertes Indeed et Jobtome sont réglées sur « stage » ou « alternance » chez le site, mais le mail ne dit pas le contrat : la piste est déduite du seul intitulé, et la plupart des offres tombent en `piste_autre` (Jobtome 33 sur 35, Indeed 187 sur 276). Côté Adzuna, la majorité des offres exigent Bac+4 ou Bac+5 et sont ignorées à la main.

## What Changes

- Le sujet du mail d'alerte devient une seconde source de piste pour Jobtome et LinkedIn : si l'intitulé de l'offre n'en dit rien et que le sujet nomme « stage » ou « alternance », l'offre prend cette piste. Indeed est exclu : son sujet est l'intitulé de la première offre, donc n'apporte rien et fausserait les autres offres du mail.
- Nouveau motif de rejet `diplome_trop_eleve` dans le préfiltre : le titre ou la description exige Bac+4, Bac+5 ou un Master, et ne mentionne ni Bac+2 ni Bac+3 ni Licence. Un Bac+3 mentionné fait primer l'offre (« Bac+3 à Bac+5 » est conservée).
- Le filtre vaut pour toutes les sources et toutes les pistes.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities

- `email-alert-source` : la piste vient du titre, puis du sujet du mail pour Jobtome et LinkedIn.
- `offer-filtering` : nouvelle règle `diplome_trop_eleve` dans l'ordre du préfiltre.

## Impact

- `src/denicheur/mail/parsers.py` (`OffreMail` reçoit le sujet), `src/denicheur/sources/email_alertes.py`, `src/denicheur/pipeline/prefilter.py` (+ module de détection du diplôme), tests et fixtures e-mail existantes.
- Aucune migration : le motif est un texte libre dans `offres.motif_rejet`.
- Hors périmètre : analyseur JobTeaser, rejet rétroactif des offres déjà en base, notification des offres rejetées.
- Limite connue : le texte Adzuna et celui des mails sont des extraits ; un Bac+5 absent de l'extrait ne sera pas détecté.
