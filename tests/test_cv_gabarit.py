import re
from pathlib import Path

import pytest

from denicheur.cv.gabarit import ErreurCv, lire_gabarit, noms_projets, remplir

MODELE = (Path(__file__).parent / "fixtures" / "cv_modele.html").read_text(encoding="utf-8")
_REPERES = re.compile(
    r"<!-- recherche -->.*?<!-- /recherche -->|<!-- accroche -->.*?<!-- /accroche -->"
    r"|<!-- projet:.*<!-- /projet -->",
    re.S,
)


def _remplir(**kw):
    args = {"accroche": "Accroche adaptée.", "recherche": "Recherche de stage", "projets": ["recettes"]}
    return remplir(MODELE, **{**args, **kw})


def test_lire_les_noms_des_blocs():
    assert noms_projets(MODELE) == ["VibeDiff", "recettes", "Les Écrans de Villeneuve"]


def test_remplacement_des_reperes_et_blocs_dans_l_ordre_demande():
    sortie = _remplir(projets=["Les Écrans de Villeneuve", "VibeDiff"])
    assert "Accroche adaptée." in sortie and "Accroche écrite à la main." not in sortie
    assert "Recherche de stage" in sortie and "Recherche fictive" not in sortie
    assert "Bloc recettes" not in sortie
    assert sortie.index("Bloc cinéma") < sortie.index("Bloc VibeDiff")


def test_le_reste_est_identique():
    assert _REPERES.sub("§", _remplir()) == _REPERES.sub("§", MODELE)


def test_valeurs_echappees():
    sortie = _remplir(accroche='<script>alert("x")</script> & co', recherche="<b>R</b>")
    assert "<script>" not in sortie and "&lt;script&gt;" in sortie and "<b>R</b>" not in sortie


def test_sans_accroche_celle_du_gabarit_reste():
    assert "Accroche écrite à la main." in _remplir(accroche=None)


@pytest.mark.parametrize("repere", ["accroche", "recherche"])
def test_repere_manquant_nomme(tmp_path, repere):
    f = tmp_path / "m.html"
    f.write_text(MODELE.replace(f"<!-- {repere} -->", ""), encoding="utf-8")
    with pytest.raises(ErreurCv, match=repere):
        lire_gabarit(f)


def test_moins_de_deux_projets(tmp_path):
    f = tmp_path / "m.html"
    f.write_text(re.sub(r"<!-- projet:(recettes|Les).*?<!-- /projet -->", "", MODELE, flags=re.S), "utf-8")
    with pytest.raises(ErreurCv, match="projet"):
        lire_gabarit(f)


def test_contenu_entre_deux_blocs_refuse(tmp_path):
    f = tmp_path / "m.html"
    f.write_text(MODELE.replace("<!-- projet:recettes -->", "<p>x</p><!-- projet:recettes -->"), "utf-8")
    with pytest.raises(ErreurCv, match="se suivre"):
        lire_gabarit(f)


def test_barre_laterale_avant_le_contenu_refusee(tmp_path):
    f = tmp_path / "m.html"
    f.write_text(
        MODELE.replace('<div class="main">', '<div class="sidebar"></div><div class="main">'), "utf-8"
    )
    with pytest.raises(ErreurCv, match="barre latérale"):
        lire_gabarit(f)


def test_gabarit_absent_sans_chemin_dans_le_message(tmp_path):
    with pytest.raises(ErreurCv) as e:
        lire_gabarit(tmp_path / "absent.html")
    assert "absent" not in str(e.value) and "introuvable" in str(e.value)


def test_gabarit_valide():
    assert lire_gabarit(Path(__file__).parent / "fixtures" / "cv_modele.html") == MODELE
