import pytest

from denicheur.cv.fichiers import ecrire_cv
from denicheur.cv.gabarit import ErreurCv


@pytest.fixture
def dossiers(tmp_path):
    sources, pdf = tmp_path / "Sources", tmp_path / "PDF"
    sources.mkdir()
    pdf.mkdir()
    return sources, pdf


def _imprimer(html, pdf):
    pdf.write_bytes(b"%PDF " + html.read_bytes())


def _ecrire(dossiers, entreprise="GE Healthcare", imprimer=_imprimer, contenu="<p>é</p>"):
    return ecrire_cv(contenu, entreprise, "Jeanne Exemple", *dossiers, imprimer)


def test_noms_attendus_et_contenu(dossiers):
    html, pdf, erreur = _ecrire(dossiers)
    assert html == dossiers[0] / "cv_ge_healthcare.html"
    assert pdf == dossiers[1] / "CV Jeanne Exemple - GE Healthcare.pdf"
    assert erreur is None and html.read_text(encoding="utf-8") == "<p>é</p>" and pdf.exists()


@pytest.mark.parametrize(("ou", "nom"), [(0, "cv_valeo.html"), (1, "CV Jeanne Exemple - Valeo.pdf")])
def test_fichier_existant_jamais_ecrase(dossiers, ou, nom):
    ancien = dossiers[ou] / nom
    ancien.write_text("ancien", encoding="utf-8")
    html, pdf, _ = _ecrire(dossiers, "Valeo")
    assert ancien.read_text(encoding="utf-8") == "ancien"
    assert (html.name, pdf.name) == ("cv_valeo (2).html", "CV Jeanne Exemple - Valeo (2).pdf")


def test_nom_hostile_assaini(dossiers):
    html, pdf, _ = _ecrire(dossiers, '..\\..\\evil/<x>:"?*')
    assert html.parent == dossiers[0] and pdf.parent == dossiers[1]
    assert not set('<>:"/\\|?*') & set(html.name + pdf.name)


def test_sans_entreprise(dossiers):
    html, pdf, _ = _ecrire(dossiers, None)
    assert (html.name, pdf.name) == ("cv_candidature.html", "CV Jeanne Exemple.pdf")


@pytest.mark.parametrize("absent", [0, 1])
def test_dossier_absent_rien_ecrit_et_message_sans_chemin(dossiers, tmp_path, absent):
    dossiers[absent].rmdir()
    with pytest.raises(ErreurCv) as e:
        _ecrire(dossiers)
    assert str(tmp_path) not in str(e.value)
    assert not list(tmp_path.rglob("*.html"))


def test_echec_du_pdf_le_html_reste(dossiers):
    def casse(html, pdf):
        raise ErreurCv("Le PDF du CV n'a pas pu être créé")

    html, pdf, erreur = _ecrire(dossiers, imprimer=casse)
    assert html.exists() and pdf is None and erreur == "Le PDF du CV n'a pas pu être créé"
