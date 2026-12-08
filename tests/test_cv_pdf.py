import shutil
import subprocess
from pathlib import Path

import pytest

from denicheur.cv import pdf as module
from denicheur.cv.gabarit import ErreurCv, lire_gabarit, remplir
from denicheur.cv.pdf import imprimer_pdf, trouver_edge

FIXTURE = Path(__file__).parent / "fixtures" / "cv_modele.html"


@pytest.fixture
def fichiers(tmp_path):
    html = tmp_path / "cv.html"
    html.write_text("<p>x</p>", encoding="utf-8")
    edge = tmp_path / "msedge.exe"
    edge.write_bytes(b"")
    return html, tmp_path / "cv.pdf", str(edge)


def _faux(monkeypatch, code=0, ecrit=True, erreur=None):
    commandes = []

    def run(commande, **kw):
        commandes.append(commande)
        if erreur:
            raise erreur
        if ecrit:
            cible = next(a for a in commande if a.startswith("--print-to-pdf="))
            Path(cible.split("=", 1)[1]).write_bytes(b"%PDF-1.4")
        return subprocess.CompletedProcess(commande, code)

    monkeypatch.setattr(module.subprocess, "run", run)
    return commandes


def test_arguments_d_edge(monkeypatch, fichiers):
    html, pdf, edge = fichiers
    commandes = _faux(monkeypatch)
    imprimer_pdf(html, pdf, edge)
    (commande,) = commandes
    assert commande[0] == edge and commande[-1] == html.resolve().as_uri()
    assert "--headless=new" in commande and "--no-pdf-header-footer" in commande
    assert f"--print-to-pdf={pdf.resolve()}" in commande
    profil = next(a for a in commande if a.startswith("--user-data-dir="))
    assert not Path(profil.split("=", 1)[1]).exists()  # profil temporaire, supprimé


def test_edge_introuvable(monkeypatch, fichiers):
    html, pdf, _ = fichiers
    monkeypatch.setattr(module, "trouver_edge", lambda _c: None)
    with pytest.raises(ErreurCv, match="PDF"):
        imprimer_pdf(html, pdf)


@pytest.mark.parametrize(
    "faux",
    [{"code": 1}, {"ecrit": False}, {"erreur": subprocess.TimeoutExpired("e", 60)}, {"erreur": OSError()}],
)
def test_echec_d_edge_message_francais_sans_chemin(monkeypatch, fichiers, faux):
    html, pdf, edge = fichiers
    _faux(monkeypatch, **faux)
    with pytest.raises(ErreurCv) as e:
        imprimer_pdf(html, pdf, edge)
    assert "PDF" in str(e.value) and str(pdf) not in str(e.value)


def test_un_pdf_existant_n_est_jamais_ecrase(monkeypatch, fichiers):
    html, pdf, edge = fichiers
    pdf.write_bytes(b"ancien")
    commandes = _faux(monkeypatch)
    with pytest.raises(ErreurCv):
        imprimer_pdf(html, pdf, edge)
    assert commandes == [] and pdf.read_bytes() == b"ancien"


def test_chemin_configure_prioritaire(fichiers):
    assert trouver_edge(fichiers[2]) == fichiers[2]


def test_chemin_configure_absent(tmp_path):
    assert trouver_edge(str(tmp_path / "absent.exe")) is None


@pytest.mark.skipif(trouver_edge(None) is None, reason="Edge absent")
def test_edge_reel_le_contenu_principal_se_lit_avant_la_barre_laterale(tmp_path):
    from pypdf import PdfReader

    html = tmp_path / "cv.html"
    shutil.copy(FIXTURE, html)
    html.write_text(
        remplir(lire_gabarit(html), accroche="Accroche adaptée.", recherche="R", projets=["recettes"]),
        encoding="utf-8",
    )
    pdf = tmp_path / "cv.pdf"
    imprimer_pdf(html, pdf)
    pages = PdfReader(pdf).pages
    texte = pages[0].extract_text()
    assert len(pages) == 1
    assert texte.index("Jeanne") < texte.index("Accroche adaptée.") < texte.index("Contact")
