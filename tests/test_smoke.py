import logging
from pathlib import Path

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

import denicheur
from denicheur.__main__ import main
from denicheur.db.base import make_engine
from denicheur.telegram.api import TelegramAPI


def test_package_imports():
    assert denicheur.__doc__


def test_stub_command(capsys):
    assert main(["stats"]) == 0
    assert "non implémenté" in capsys.readouterr().out


def test_init_db_migre_la_base(tmp_path, monkeypatch, capsys):
    url = f"sqlite:///{tmp_path / 'cli.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    assert main(["init-db"]) == 0
    assert "non implémenté" not in capsys.readouterr().out
    assert "offres" in inspect(make_engine(url)).get_table_names()


def _env_sans_reseau(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'run.db'}")
    for cle in (
        "LBA_API_KEY",
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_CHAT_ID",
        "GMAIL_USER",
        "GMAIL_APP_PASSWORD",
        "LETTRES_DIR",
        "CV_SOURCES_DIR",
        "CV_PDF_DIR",
        "ADZUNA_APP_ID",
        "ADZUNA_APP_KEY",
    ):
        monkeypatch.setenv(cle, "")  # vide = absent ; load_dotenv n'écrase pas
    monkeypatch.setattr("denicheur.__main__.actualiser_entreprises", lambda *a, **k: [])  # jamais le réseau


def test_run_mode_invalide_refuse():
    with pytest.raises(SystemExit) as e:
        main(["run", "--mode", "inconnu"])
    assert e.value.code == 2


def test_run_dry_run_sans_envoi(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "1")

    def interdit(*a, **k):
        raise AssertionError("envoi Telegram en dry-run")

    monkeypatch.setattr(TelegramAPI, "send_message", interdit)
    assert main(["run", "--dry-run"]) == 0
    assert "dry-run" in capsys.readouterr().out
    with Session(make_engine(f"sqlite:///{tmp_path / 'run.db'}")) as s:
        assert s.execute(text("select count(*) from executions")).scalar() == 1


def test_run_sans_mot_de_passe_aucune_connexion_imap(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("GMAIL_USER", "moi@exemple.fr")  # mot de passe absent

    def interdit(*a, **k):
        raise AssertionError("connexion IMAP sans mot de passe")

    monkeypatch.setattr("imaplib.IMAP4_SSL", interdit)
    assert main(["run", "--mode", "alternance", "--dry-run"]) == 0
    assert "Erreur" not in capsys.readouterr().out


def test_run_avec_identifiants_la_source_email_est_collectee(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("GMAIL_USER", "moi@exemple.fr")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "secret")
    appels = []

    def faux_lire(user, password, since):
        appels.append((user, password))
        return []

    monkeypatch.setattr("denicheur.__main__.lire_alertes", faux_lire)
    assert main(["run", "--mode", "alternance", "--dry-run"]) == 0
    assert appels == [("moi@exemple.fr", "secret")]


@pytest.mark.parametrize("present", ["ADZUNA_APP_ID", "ADZUNA_APP_KEY"])
def test_run_avec_une_seule_valeur_adzuna_aucune_requete(tmp_path, monkeypatch, capsys, present):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv(present, "valeur-seule")
    appels = []
    monkeypatch.setattr("denicheur.__main__.adzuna.collecter", lambda *a, **k: appels.append(a) or [])
    assert main(["run", "--mode", "stage", "--dry-run"]) == 0
    assert appels == [] and "Erreur" not in capsys.readouterr().out


def test_run_avec_cles_adzuna_la_source_est_appelee_sans_cle_lba(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("LBA_API_KEY", "cle-lba-secrete")
    monkeypatch.setenv("ADZUNA_APP_ID", "mon-id")
    monkeypatch.setenv("ADZUNA_APP_KEY", "ma-cle")
    appels = []

    def faux(config, http, now, app_id, app_key):
        appels.append((app_id, app_key, dict(http.headers)))
        return []

    monkeypatch.setattr("denicheur.__main__.adzuna.collecter", faux)
    assert main(["run", "--mode", "stage", "--dry-run"]) == 0
    assert [(a, k) for a, k, _ in appels] == [("mon-id", "ma-cle")]
    assert "authorization" not in {h.lower() for h in appels[0][2]}  # la clé LBA ne part pas chez Adzuna
    sortie = capsys.readouterr().out
    assert "ma-cle" not in sortie and "mon-id" not in sortie


def test_run_echec_code_1(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)

    def casse(*a, **k):
        raise RuntimeError("x")

    monkeypatch.setattr("denicheur.scoring.service.scorer_offres", casse)
    monkeypatch.setattr("denicheur.pipeline.run.scorer_offres", casse)
    assert main(["run", "--dry-run"]) == 1
    assert "échec" in capsys.readouterr().out


def test_aucun_smtplib_dans_src():
    # L'envoi de candidature reste humain : le code ne parle jamais SMTP.
    racine = Path(__file__).parent.parent / "src"
    assert not [p for p in racine.rglob("*.py") if "smtplib" in p.read_text(encoding="utf-8")]


def test_bot_sans_chat_id_aide_et_code_1_sans_reseau(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")

    def interdit(*a, **k):
        raise AssertionError("aucun appel réseau attendu")

    monkeypatch.setattr(TelegramAPI, "get_updates", interdit)
    monkeypatch.setattr(TelegramAPI, "delete_webhook", interdit)
    assert main(["bot"]) == 1
    assert "TELEGRAM_CHAT_ID" in capsys.readouterr().out


def test_bot_sans_jeton_code_1(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)
    assert main(["bot"]) == 1
    assert "TELEGRAM_BOT_TOKEN" in capsys.readouterr().out


def test_bot_lance_la_boucle_pour_le_chat_configure(tmp_path, monkeypatch):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "77")
    recu = []
    monkeypatch.setattr("denicheur.__main__.boucle", recu.append)
    assert main(["bot"]) == 0
    assert recu[0].chat_id == "77"
    for nom in ("httpx", "httpcore"):  # leurs URL contiennent le jeton du bot
        assert logging.getLogger(nom).getEffectiveLevel() >= logging.WARNING


def test_bot_branche_la_redaction_et_le_depot_gmail_quand_les_identifiants_existent(tmp_path, monkeypatch):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "77")
    monkeypatch.setenv("GMAIL_USER", "moi@exemple.fr")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "mdp")
    recu, depots = [], []
    monkeypatch.setattr("denicheur.__main__.boucle", recu.append)
    monkeypatch.setattr("denicheur.__main__.creer_brouillon", lambda *a, **k: depots.append(a))
    assert main(["bot"]) == 0
    deps = recu[0]
    assert deps.redacteur is not None and deps.deposer is not None
    deps.deposer("Sujet", "Corps", [])
    assert depots == [("moi@exemple.fr", "mdp", "Sujet", "Corps")]


def test_bot_sans_identifiants_gmail_pas_de_depot(tmp_path, monkeypatch):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "77")
    monkeypatch.setenv("GMAIL_USER", "")  # vide = absent ; delenv laisserait load_dotenv relire le vrai .env
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "")
    recu = []
    monkeypatch.setattr("denicheur.__main__.boucle", recu.append)
    assert main(["bot"]) == 0
    assert recu[0].deposer is None and recu[0].redacteur is not None


def test_bot_dossier_des_lettres_par_defaut_ou_depuis_l_environnement(tmp_path, monkeypatch):
    from denicheur.redaction.documents import DOSSIER_LETTRES

    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "77")
    recu = []
    monkeypatch.setattr("denicheur.__main__.boucle", recu.append)
    assert main(["bot"]) == 0
    assert recu[0].dossier_lettres == DOSSIER_LETTRES
    monkeypatch.setenv("LETTRES_DIR", str(tmp_path / "ailleurs"))
    assert main(["bot"]) == 0
    assert recu[1].dossier_lettres == tmp_path / "ailleurs"


def test_bot_dossiers_des_cv_par_defaut_ou_depuis_l_environnement(tmp_path, monkeypatch):
    from denicheur.cv.fichiers import DOSSIER_PDF, DOSSIER_SOURCES

    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "77")
    recu = []
    monkeypatch.setattr("denicheur.__main__.boucle", recu.append)
    assert main(["bot"]) == 0
    assert (recu[0].dossier_cv_sources, recu[0].dossier_cv_pdf) == (DOSSIER_SOURCES, DOSSIER_PDF)
    assert recu[0].cv is not None
    monkeypatch.setenv("CV_SOURCES_DIR", str(tmp_path / "s"))
    monkeypatch.setenv("CV_PDF_DIR", str(tmp_path / "p"))
    assert main(["bot"]) == 0
    assert (recu[1].dossier_cv_sources, recu[1].dossier_cv_pdf) == (tmp_path / "s", tmp_path / "p")


def _csv_entreprises(tmp_path):
    chemin = tmp_path / "e.csv"
    chemin.write_text(
        "rang;entreprise;effectif;activite;naf;adresse;distance_km;candidature_spontanee_url;siret\n"
        "1;ACME;10-19;Conseil;62.02A;1 rue X 78000 VERSAILLES;4.7;https://lba/x;12345678900011\n"
        "2;SANS SIRET;10-19;Conseil;62.02A;1 rue X 78000 VERSAILLES;4.7;;\n",
        encoding="utf-8-sig",
    )
    return chemin


def test_import_entreprises_bilan_en_francais(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'i.db'}")
    assert main(["import-entreprises", str(_csv_entreprises(tmp_path))]) == 0
    sortie = capsys.readouterr().out
    assert "créées 1 · mises à jour 0 · ignorées 1" in sortie
    assert main(["import-entreprises", str(_csv_entreprises(tmp_path))]) == 0
    assert "créées 0 · mises à jour 1 · ignorées 1" in capsys.readouterr().out


def test_import_entreprises_fichier_absent_code_1_sans_trace(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'i.db'}")
    assert main(["import-entreprises", str(tmp_path / "absent.csv")]) == 1
    sortie = capsys.readouterr()
    assert "introuvable" in sortie.out and "Traceback" not in sortie.out + sortie.err
    assert str(tmp_path) not in sortie.out


def test_import_entreprises_sans_fichier_refuse():
    with pytest.raises(SystemExit):
        main(["import-entreprises"])


def test_import_entreprises_fichier_illisible_code_1(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'i.db'}")
    mauvais = tmp_path / "latin.csv"
    mauvais.write_bytes("rang;entreprise\n1;Société\n".encode("latin-1"))
    assert main(["import-entreprises", str(mauvais)]) == 1
    assert "illisible" in capsys.readouterr().out


def test_actualisation_des_entreprises_sans_la_cle_lba_vers_l_api_publique(monkeypatch):
    from datetime import UTC, datetime

    import httpx

    from denicheur.__main__ import CONFIG, _entreprises
    from denicheur.config import load_config

    recu = {}

    def faux(session, config, now, recruteurs, http_publique, **kw):
        recu.update(recruteurs=recruteurs, publique=http_publique)
        return ["x"]

    monkeypatch.setattr("denicheur.__main__.actualiser_entreprises", faux)
    appels = []
    monkeypatch.setattr(
        "denicheur.__main__.collecter_recruteurs", lambda config, http: appels.append(http) or []
    )
    lba = httpx.Client(headers={"Authorization": "Bearer cle-lba-secrete"})
    config = load_config(CONFIG)
    assert _entreprises(lba)(None, config, datetime.now(UTC)) == ["x"]
    assert "authorization" not in recu["publique"].headers
    assert recu["publique"] is not lba
    recu["recruteurs"]()
    assert appels == [lba]


def test_run_reporte_pendant_un_jeu_sans_rien_lancer(tmp_path, monkeypatch, capsys):
    _env_sans_reseau(tmp_path, monkeypatch)
    monkeypatch.setattr("denicheur.__main__.jeu_en_cours", lambda _jeux: "Overwatch.exe")

    def interdit(*a, **k):
        raise AssertionError("travail lancé pendant un jeu")

    monkeypatch.setattr("denicheur.__main__.ollama_actif", interdit)
    monkeypatch.setattr("denicheur.__main__.executer", interdit)
    assert main(["run", "--dry-run"]) == 0
    assert "Run reporté : Overwatch.exe en cours" in capsys.readouterr().out
    with Session(make_engine(f"sqlite:///{tmp_path / 'run.db'}")) as s:
        # aucun horodatage écrit : le run suivant rattrape le travail dû
        assert s.execute(text("select count(*) from executions")).scalar() == 0
        assert s.execute(text("select count(*) from parametres")).scalar() == 0


def test_run_cherche_les_jeux_de_la_configuration(tmp_path, monkeypatch):
    _env_sans_reseau(tmp_path, monkeypatch)
    demandes = []
    monkeypatch.setattr("denicheur.__main__.jeu_en_cours", lambda jeux: demandes.append(jeux))
    assert main(["run", "--dry-run"]) == 0
    assert "Overwatch.exe" in demandes[0]
