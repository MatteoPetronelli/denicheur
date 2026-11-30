# Proposal

## Why

Ollama tourne en permanence et occupe environ 2 Go de RAM au repos, alors qu'il ne sert que pendant la notation d'une collecte (`run`) et la rédaction d'un brouillon dans le bot. En parallèle, `mots_cles_titre` rejette des offres pertinentes (« Développeur Rust », « Ingénieur DevOps ») parce que la liste de mots-clés est trop courte.

## What Changes

- `run` démarre Ollama s'il n'est pas déjà lancé, puis l'arrête (avec ses sous-processus) une fois la collecte, la notation et l'envoi Telegram terminés, y compris en `--dry-run` et en cas d'échec.
- Le bot fait de même autour de chaque rédaction de brouillon (offre ou entreprise).
- Un Ollama déjà lancé par l'utilisateur n'est jamais arrêté.
- Ollama introuvable ou lent à démarrer : comportement actuel conservé (« Ollama indisponible », notation dégradée).
- `config/recherches.yaml` : `mots_cles_titre` élargi aux langages, métiers et domaines techniques courants (rust, java, c++, c#, php, devops, cloud, cybersécurité, réseau, mobile, ingénieur, programmeur…). Le filtre reste en place.
- README : désactiver le démarrage automatique d'Ollama à l'ouverture de session.

## Capabilities

### New Capabilities
- `ollama-lifecycle`: démarrage d'Ollama à la demande pour les appels LLM et arrêt après usage.

### Modified Capabilities
- `offer-filtering`: les mots-clés du titre couvrent les langages et métiers techniques courants.

## Impact

- Nouveau module `src/denicheur/ollama_local.py` ; branchements dans `src/denicheur/__main__.py` (`_run`) et `src/denicheur/telegram/bot.py` (`_generer`).
- `config/recherches.yaml`, `README.md`, tests `tests/test_ollama_local.py` et `tests/test_pipeline.py`.
- Aucune dépendance nouvelle (httpx, subprocess, shutil). Windows uniquement (`taskkill`), conforme au projet.
