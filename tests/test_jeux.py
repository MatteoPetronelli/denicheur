import subprocess

import pytest

from denicheur.jeux import jeu_en_cours

SORTIE = (
    '"System Idle Process","0","Services","0","8 K"\n'
    '"overwatch.exe","4120","Console","1","812 000 K"\n'
    '"League of Legends.exe","9001","Console","1","1 024 000 K"\n'
)


def test_trouve_un_jeu_sans_tenir_compte_de_la_casse():
    assert jeu_en_cours(["Overwatch.exe"], lambda: SORTIE) == "Overwatch.exe"


def test_trouve_un_nom_avec_des_espaces():
    assert jeu_en_cours(["League of Legends.exe"], lambda: SORTIE) == "League of Legends.exe"


def test_aucun_jeu():
    assert jeu_en_cours(["VALORANT-Win64-Shipping.exe", "watch.exe"], lambda: SORTIE) is None


def test_liste_vide_ne_lit_pas_les_processus():
    def interdit():
        raise AssertionError("tasklist appelé")

    assert jeu_en_cours([], interdit) is None


@pytest.mark.parametrize(
    "erreur",
    [OSError("absent"), subprocess.CalledProcessError(1, "tasklist"), subprocess.TimeoutExpired("t", 30)],
)
def test_liste_des_processus_illisible_ne_bloque_pas(erreur):
    def casse():
        raise erreur

    assert jeu_en_cours(["Overwatch.exe"], casse) is None
