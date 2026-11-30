"""Démo d'entretien : base fictive isolée, tableau de bord sur le port 3001, pipeline en dry-run.

    py scripts/demo.py            recrée demo/demo.db puis lance le tableau de bord de démo
    py scripts/demo.py pipeline   lance `run --mode alternance --dry-run` sur la base de démo

Rien n'est lu ni écrit dans denicheur.db, la boîte Gmail ou le chat Telegram.
"""

import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Mapping
from datetime import date, datetime, time, timedelta
from pathlib import Path

from demo_donnees import (
    BROUILLONS,
    BROUILLONS_SPONTANES,
    ENTREPRISES,
    EXECUTIONS,
    LISTEES,
    OFFRES,
    REJETEES,
    SPONTANEES,
)
from sqlalchemy import create_engine

from denicheur.db.base import migrer
from denicheur.db.tables import brouillons, candidatures, entreprises, executions, offres, scores

RACINE = Path(__file__).resolve().parents[1]
WEB = RACINE / "web"
CHEMIN = RACINE / "demo" / "demo.db"
PORT = "3001"
TABLES = ("offres", "scores", "entreprises", "candidatures", "brouillons", "executions")
VARIABLES_COUPEES = ("GMAIL_USER", "GMAIL_APP_PASSWORD", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")
_ENVOYEES = {"candidature_envoyee", "relancee", "entretien", "offre", "refus", "sans_reponse"}


class CheminRefuse(Exception):
    pass


def verifier_chemin(chemin: Path, racine: Path = RACINE) -> Path:
    """La démo n'écrit que dans `racine/demo/`, jamais dans la base réelle."""
    resolu = chemin.resolve()
    if resolu == (racine / "denicheur.db").resolve() or resolu.parent != (racine / "demo").resolve():
        raise CheminRefuse(f"Chemin refusé : la base de démo doit être dans {racine / 'demo'}, pas {resolu}")
    return resolu


def creer_base(chemin: Path, jour: date) -> None:
    """Supprime puis recrée la base de démo, migrée au schéma courant ; dates relatives à `jour`."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    for suffixe in ("", "-wal", "-shm"):
        Path(f"{chemin}{suffixe}").unlink(missing_ok=True)
    url = f"sqlite:///{chemin.resolve().as_posix()}"
    migrer(url)

    def quand(age: int, heure: int = 8, minute: int = 30) -> datetime:
        return datetime.combine(jour, time(heure, minute)) - timedelta(days=age)

    moteur = create_engine(url)
    try:
        with moteur.begin() as c:
            for i, e in enumerate(ENTREPRISES):
                c.execute(entreprises.insert().values(
                    id=i + 1, siret=f"99999{i:09d}", nom=e.nom, activite=e.activite, naf=e.naf,
                    effectif=e.effectif, commune=e.commune, distance_km=e.distance_km, priorite=i + 1,
                    url_candidature=f"https://exemple.fr/demo/entreprise-{i + 1}", origine=e.origine,
                    listee_le=quand(2) if i in LISTEES or i in dict(SPONTANEES) else None,
                    cree_le=quand(14), maj_le=quand(2),
                ))  # fmt: skip

            candidature_de_l_offre: dict[int, int] = {}
            for i, o in enumerate(OFFRES):
                e = ENTREPRISES[o.entreprise]
                vue = quand(o.age, 9)
                c.execute(offres.insert().values(
                    id=i + 1, source=o.source, source_id=f"demo-{i + 1}",
                    url=f"https://exemple.fr/demo/offre-{i + 1}",
                    cle_dedup=hashlib.sha256(f"{o.titre}|{e.nom}".encode()).hexdigest(), titre=o.titre,
                    entreprise=e.nom, siret=f"99999{o.entreprise:09d}", commune=e.commune,
                    distance_km=e.distance_km, piste=o.piste, duree_mois=12 if o.piste == "alternance" else 6,
                    debut_des_que_possible=True, description=o.description,
                    publiee_le=vue - timedelta(days=1),
                    vue_le=vue, notifiee_le=vue if o.score >= 65 else None,
                ))  # fmt: skip
                c.execute(scores.insert().values(
                    offre_id=i + 1, piste=o.piste, score=o.score, points_forts=o.points_forts,
                    points_faibles=o.points_faibles, alerte=o.alerte, projet_a_citer=o.projet,
                    resume=o.resume,
                    modele="llama3.1:8b", prompt_tokens=1800, output_tokens=220, duree_s=16.0, cree_le=vue,
                ))  # fmt: skip
                if o.statut:
                    envoyee = vue + timedelta(days=1) if o.statut in _ENVOYEES else None
                    r = c.execute(candidatures.insert().values(
                        offre_id=i + 1, statut=o.statut, envoyee_le=envoyee,
                        rappel_le=envoyee + timedelta(days=7) if envoyee else None,
                        relance_le=(
                            envoyee + timedelta(days=7) if o.statut == "relancee" and envoyee else None
                        ),
                        cree_le=vue, maj_le=quand(max(o.age - 1, 0), 18),
                    ))  # fmt: skip
                    candidature_de_l_offre[i] = r.inserted_primary_key[0]

            for j, (titre, indice, motif) in enumerate(REJETEES, start=len(OFFRES) + 1):
                e = ENTREPRISES[indice]
                vue = quand(j % 14, 9, 15)
                c.execute(offres.insert().values(
                    id=j, source="lba", source_id=f"demo-{j}", url=f"https://exemple.fr/demo/offre-{j}",
                    cle_dedup=hashlib.sha256(f"{titre}|{e.nom}".encode()).hexdigest(), titre=titre,
                    entreprise=e.nom, siret=f"99999{indice:09d}", commune=e.commune,
                    distance_km=e.distance_km,
                    piste="autre" if motif == "piste_autre" else "alternance", description=titre,
                    motif_rejet=motif, vue_le=vue,
                ))  # fmt: skip

            candidature_de_l_entreprise: dict[int, int] = {}
            for indice, statut in SPONTANEES:
                envoyee = quand(3, 10) if statut in _ENVOYEES else None
                r = c.execute(candidatures.insert().values(
                    entreprise_id=indice + 1, statut=statut, envoyee_le=envoyee,
                    rappel_le=envoyee + timedelta(days=7) if envoyee else None,
                    cree_le=quand(4), maj_le=quand(3),
                ))  # fmt: skip
                candidature_de_l_entreprise[indice] = r.inserted_primary_key[0]
                if envoyee:
                    c.execute(
                        entreprises.update()
                        .where(entreprises.c.id == indice + 1)
                        .values(contactee_le=envoyee)
                    )

            for cibles, brouillons_de in (
                (candidature_de_l_offre, BROUILLONS),
                (candidature_de_l_entreprise, BROUILLONS_SPONTANES),
            ):
                for indice, (type_, contenu) in brouillons_de.items():
                    c.execute(brouillons.insert().values(
                        candidature_id=cibles[indice], type=type_, contenu=contenu, gmail_draft=True,
                        cree_le=quand(3, 11),
                    ))  # fmt: skip

            for age, mode, collectees, retenues, notees, notifiees, duree, erreurs in EXECUTIONS:
                debut = quand(age)
                c.execute(executions.insert().values(
                    debut=debut, fin=debut + timedelta(seconds=duree + 20), mode=mode,
                    offres_collectees=collectees, offres_retenues=retenues, offres_scorees=notees,
                    offres_notifiees=notifiees, erreurs=json.loads(json.dumps(erreurs)), duree_llm_s=duree,
                ))  # fmt: skip
    finally:
        moteur.dispose()


def environnement_pipeline(env: Mapping[str, str], chemin: Path) -> dict[str, str]:
    """Copie de `env` qui envoie le run vers la base de démo, sans Gmail ni Telegram.

    Les variables vides restent prioritaires sur `.env` (load_dotenv n'écrase pas) et
    load_secrets les traite comme absentes.
    """
    resultat = dict(env)
    resultat["DATABASE_URL"] = f"sqlite:///{chemin.resolve().as_posix()}"
    for cle in VARIABLES_COUPEES:
        resultat[cle] = ""
    return resultat


def lancer_dashboard(chemin: Path, web: Path = WEB) -> int:
    if not (web / "build" / "index.js").exists():
        print("Tableau de bord non construit : lance d'abord `cd web && npm run build`.")
        return 1
    print(f"Démo : http://127.0.0.1:{PORT} (Ctrl+C pour arrêter)", flush=True)
    env = {**os.environ, "PORT": PORT, "DB_PATH": str(chemin.resolve())}
    try:
        return subprocess.run(["node", "scripts/start.js"], cwd=web, env=env, check=False).returncode
    except KeyboardInterrupt:
        return 0


def lancer_pipeline(chemin: Path) -> int:
    if not chemin.exists():
        creer_base(chemin, date.today())
    print("Pipeline de démo : La bonne alternance + notation Ollama, sans Gmail ni Telegram.", flush=True)
    commande = [sys.executable, "-m", "denicheur", "run", "--mode", "alternance", "--dry-run"]
    env = environnement_pipeline(os.environ, chemin)
    return subprocess.run(commande, cwd=RACINE, env=env, check=False).returncode


def main(argv: list[str]) -> int:
    try:
        chemin = verifier_chemin(CHEMIN, RACINE)
    except CheminRefuse as e:
        print(e)
        return 1
    if argv[:1] == ["pipeline"]:
        return lancer_pipeline(chemin)
    if argv:
        print(__doc__)
        return 2
    try:
        creer_base(chemin, date.today())
    except PermissionError:
        print("Base de démo utilisée par un autre processus : arrête d'abord le tableau de bord de démo.")
        return 1
    print(f"Base de démo recréée : {chemin}", flush=True)
    return lancer_dashboard(chemin)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main(sys.argv[1:]))
