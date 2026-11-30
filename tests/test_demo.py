"""Base de démonstration : contenu, confidentialité, isolation et lanceur (hors réseau)."""

import contextlib
import gc
import json
import re
import sqlite3
from datetime import date
from pathlib import Path

import pytest

import demo

RACINE = Path(__file__).resolve().parents[1]
JOUR = date(2026, 12, 1)
STATUTS_KANBAN = {
    "interessante",
    "candidature_envoyee",
    "relancee",
    "entretien",
    "offre",
    "refus",
    "sans_reponse",
}
TELEPHONE = re.compile(r"\b0[1-9](?: ?\d\d){4}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


@pytest.fixture
def base(tmp_path):
    chemin = tmp_path / "demo" / "demo.db"
    demo.creer_base(chemin, JOUR)
    connexion = sqlite3.connect(chemin)
    yield connexion
    connexion.close()


def _valeurs(connexion):
    for (table,) in connexion.execute("select name from sqlite_master where type='table'"):
        for ligne in connexion.execute(f"select * from {table}"):  # noqa: S608 - noms lus dans sqlite_master
            yield from (v for v in ligne if isinstance(v, str))


def test_contenu_minimal(base):
    n = lambda sql: base.execute(sql).fetchone()[0]  # noqa: E731
    assert n("select count(*) from offres o join scores s on s.offre_id = o.id") >= 25
    assert n("select count(distinct piste) from offres where piste in ('alternance', 'stage')") == 2
    assert n("select count(*) from entreprises") >= 20
    assert n("select count(*) from brouillons") >= 3
    assert n("select count(*) from executions") >= 10
    statuts = {s for (s,) in base.execute("select statut from candidatures")}
    assert statuts >= STATUTS_KANBAN


def test_executions_sur_deux_semaines(base):
    jours = {d[:10] for (d,) in base.execute("select debut from executions")}
    assert min(jours) >= "2026-11-17"
    assert max(jours) <= "2026-12-01"
    assert len(jours) >= 10


def test_scores_lisibles_par_le_dashboard(base):
    for score, forts, faibles, resume in base.execute(
        "select score, points_forts, points_faibles, resume from scores"
    ):
        assert 0 <= score <= 100
        assert isinstance(json.loads(forts), list) and json.loads(forts)
        assert isinstance(json.loads(faibles), list)
        assert resume.strip()


def test_aucune_coordonnee(base):
    for valeur in _valeurs(base):
        assert not TELEPHONE.search(valeur), valeur
        assert not EMAIL.search(valeur), valeur


def test_rien_de_l_identite_reelle(base):
    identite = RACINE / "profile" / "identite.md"
    if not identite.exists():
        pytest.skip("profile/identite.md absent")
    morceaux = [
        v.strip()
        for ligne in identite.read_text(encoding="utf-8").splitlines()
        for v in [ligne.partition(":")[2]]
        if len(v.strip()) >= 4
    ]
    for valeur in _valeurs(base):
        for morceau in morceaux:
            assert morceau not in valeur


def test_siret_et_url_fictifs(base):
    sirets = [
        s for (s,) in base.execute("select siret from entreprises union all select siret from offres") if s
    ]
    assert sirets
    assert all(re.fullmatch(r"99999\d{9}", s) for s in sirets)
    urls = [
        u
        for (u,) in base.execute("select url from offres union all select url_candidature from entreprises")
        if u
    ]
    assert all(u.startswith("https://exemple.fr/demo/") for u in urls)


def test_deterministe(tmp_path):
    lignes = []
    for nom in ("a", "b"):
        chemin = tmp_path / nom / "demo" / "demo.db"
        demo.creer_base(chemin, JOUR)
        with contextlib.closing(sqlite3.connect(chemin)) as c, c:
            lignes.append([c.execute(f"select * from {t} order by 1").fetchall() for t in demo.TABLES])  # noqa: S608
    assert lignes[0] == lignes[1]


def test_recreee_a_chaque_lancement(tmp_path):
    chemin = tmp_path / "demo" / "demo.db"
    demo.creer_base(chemin, JOUR)
    with contextlib.closing(sqlite3.connect(chemin)) as c, c:
        c.execute("delete from candidatures")
    # Le moteur d'Alembic (migrations/env.py) garde une connexion jusqu'au ramasse-miettes ;
    # en usage réel chaque lancement est un nouveau processus.
    gc.collect()
    demo.creer_base(chemin, JOUR)
    with contextlib.closing(sqlite3.connect(chemin)) as c, c:
        assert c.execute("select count(*) from candidatures").fetchone()[0] > 0


# --- Isolation -------------------------------------------------------------------------------


def test_chemin_de_demo_accepte(tmp_path):
    assert (
        demo.verifier_chemin(tmp_path / "demo" / "demo.db", tmp_path)
        == (tmp_path / "demo" / "demo.db").resolve()
    )


@pytest.mark.parametrize("relatif", ["denicheur.db", "demo/../denicheur.db", "autre/demo.db"])
def test_chemin_refuse(tmp_path, relatif):
    with pytest.raises(demo.CheminRefuse, match="démo"):
        demo.verifier_chemin(tmp_path / relatif, tmp_path)
    assert list(tmp_path.iterdir()) == []


# --- Lanceur ---------------------------------------------------------------------------------


def test_environnement_pipeline_coupe_mail_et_telegram(tmp_path):
    env = {
        "GMAIL_USER": "moi",
        "GMAIL_APP_PASSWORD": "x",
        "TELEGRAM_BOT_TOKEN": "t",
        "TELEGRAM_CHAT_ID": "1",
        "PATH": "p",
    }
    chemin = tmp_path / "demo" / "demo.db"
    resultat = demo.environnement_pipeline(env, chemin)
    assert env["GMAIL_USER"] == "moi"  # l'original n'est pas modifié
    assert resultat["DATABASE_URL"] == f"sqlite:///{chemin.resolve().as_posix()}"
    for cle in demo.VARIABLES_COUPEES:
        assert resultat[cle] == ""
    assert resultat["PATH"] == "p"


def test_dotenv_n_ecrase_pas_les_valeurs_vides(tmp_path, monkeypatch):
    from dotenv import load_dotenv

    from denicheur.config import load_secrets

    (tmp_path / ".env").write_text(
        "GMAIL_USER=vrai\nGMAIL_APP_PASSWORD=vrai\nDATABASE_URL=sqlite:///vraie.db\n"
    )
    env = demo.environnement_pipeline({}, tmp_path / "demo" / "demo.db")
    for cle, valeur in env.items():
        monkeypatch.setenv(cle, valeur)
    load_dotenv(tmp_path / ".env")
    import os

    secrets = load_secrets(os.environ)
    assert secrets.gmail_user is None
    assert secrets.gmail_app_password is None
    assert secrets.database_url.endswith("demo/demo.db")


def test_base_ouverte_message_clair(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(demo, "CHEMIN", tmp_path / "demo" / "demo.db")
    monkeypatch.setattr(demo, "RACINE", tmp_path)

    def occupee(*_args):
        raise PermissionError

    monkeypatch.setattr(demo, "creer_base", occupee)
    assert demo.main([]) == 1
    assert "utilisée" in capsys.readouterr().out


def test_dashboard_sans_build(tmp_path, capsys):
    assert demo.lancer_dashboard(tmp_path / "demo" / "demo.db", web=tmp_path / "web") == 1
    assert "npm run build" in capsys.readouterr().out
