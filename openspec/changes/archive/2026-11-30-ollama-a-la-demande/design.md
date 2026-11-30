# Design

## Context

Les appels LLM passent par `POST {llm.url}/api/chat` (`scoring/llm.py`, `redaction/service.py`) ; une `ConnectError` devient `OllamaIndisponible`, déjà géré (notation dégradée dans `run`, message `ECHEC_OLLAMA` dans le bot). Aucun code ne démarre ni n'arrête Ollama. `run` est lancé toutes les heures par le Planificateur ; le bot tourne en continu.

## Goals / Non-Goals

**Goals:** Ollama absent de la RAM entre deux usages ; aucun changement dans les clients LLM.

**Non-Goals:** gérer l'application de barre des tâches d'Ollama (action manuelle, README) ; garder Ollama chaud entre deux brouillons rapprochés.

## Decisions

- **Un context manager `ollama_actif(url)`** dans `src/denicheur/ollama_local.py`, utilisé autour de `executer(...)` dans `_run` et autour de l'appel au rédacteur dans `_generer` du bot. Un seul point d'entrée, les clients LLM restent inchangés. Alternative écartée : démarrer dans `OllamaScorer`/`Redacteur` (plusieurs appels par run, arrêt difficile à placer).
- **Sonde `GET {url}/api/version`** (timeout 2 s) : endpoint léger, ne charge pas de modèle.
- **Exécutable** : `shutil.which("ollama")`, sinon `%LOCALAPPDATA%\Programs\Ollama\ollama.exe` (installation par défaut ; la tâche S4U peut avoir un PATH réduit).
- **Lancement** : `subprocess.Popen([exe, "serve"], creationflags=CREATE_NO_WINDOW, stdout/stderr=DEVNULL)`, attente par pas de 0,5 s jusqu'à 30 s.
- **Arrêt** : `taskkill /PID <pid> /T /F`. `ollama serve` lance un `ollama runner` qui détient le modèle ; `Popen.terminate()` le laisserait orphelin avec la RAM.
- **Instance existante non touchée** : si la sonde répond au départ, on ne lance ni n'arrête rien.
- **Mots-clés** : simple ajout dans `config/recherches.yaml`. Le matcher mot entier existant (`(?<!\w)…(?!\w)`) gère `c++`, `c#`, `.net` ; un test le prouve.

## Risks / Trade-offs

- [Premier brouillon plus lent (~15-30 s de chargement)] → accepté par l'utilisateur.
- [Run et bot simultanés : l'un lance, l'autre voit une instance « existante » ; si le lanceur l'arrête, l'autre appel échoue en « Ollama indisponible »] → rare, échec contenu et déjà géré.
- [Mots courts (`go`, `it`, `si`, `c`) → faux positifs] → acceptés, le LLM note ensuite ; retirer un mot s'il amène du bruit.
- [Ollama relancé par l'appli de barre des tâches] → README : désactiver son démarrage automatique.
