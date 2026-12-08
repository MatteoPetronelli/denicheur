import json
from pathlib import Path

import httpx
import pytest

from denicheur.config import load_config
from denicheur.cv.gabarit import ErreurCv
from denicheur.cv.service import generer_cv
from denicheur.models import Piste
from denicheur.redaction.cible import Cible
from denicheur.scoring.llm import OllamaIndisponible

cfg = load_config("config/recherches.yaml")
GABARIT = Path(__file__).parent / "fixtures" / "cv_modele.html"
CATALOGUE = (
    "projet recettes: https://exemple.test/r | Next.js, React, TypeScript ; partage de recettes\n"
    "projet VibeDiff: https://exemple.test/v | Rust, Tree-Sitter ; diff de code\n"
    "projet Les Écrans de Villeneuve: https://exemple.test/c | Java, Spring Boot ; billetterie\n"
    "projet Absent du gabarit: https://exemple.test/a | Rust, Tree-Sitter, Kafka ; autre\n"
)
HOOK = (
    "Étudiant en troisième année de Bachelor Informatique, je développe des outils concrets et testés. "
    "Je souhaite mettre ces acquis au service de votre équipe, avec autonomie, rigueur et curiosité, "
    "sur des sujets qui demandent de comprendre le besoin avant d'écrire du code."
)


@pytest.fixture
def dossier(tmp_path):
    (tmp_path / "profil.md").write_text("Compétences : React, Rust, Java.", encoding="utf-8")
    (tmp_path / "liens.md").write_text(CATALOGUE, encoding="utf-8")
    return tmp_path


class Ollama:
    def __init__(self, *reponses):
        self.reponses, self.corps = list(reponses), []

    def __call__(self, requete):
        self.corps.append(json.loads(requete.content))
        r = self.reponses.pop(0)
        if isinstance(r, Exception):
            raise r
        return httpx.Response(200, json={"message": {"content": r}})


def _ok(texte=HOOK):
    return json.dumps({"accroche": texte})


def _generer(
    ollama, dossier, piste=Piste.ALTERNANCE, texte="Développeur Rust\nTree-Sitter", poste="Dev Rust"
):
    return generer_cv(
        Cible("ACME", poste), piste, texte,
        llm=cfg.llm, http=httpx.Client(transport=httpx.MockTransport(ollama)),
        gabarit=GABARIT, dossier=dossier,
    )  # fmt: skip


def test_accroche_du_modele_et_deux_projets_choisis_par_le_code(dossier):
    ollama = Ollama(_ok())
    cv = _generer(ollama, dossier)
    assert cv.projets[0] == "VibeDiff" and len(set(cv.projets)) == 2
    assert "Absent du gabarit" not in cv.projets  # sans bloc dans le gabarit
    assert HOOK.split(",")[0] in cv.html and not cv.accroche_repli
    assert cv.html.index("Bloc VibeDiff") == min(
        i for i in (cv.html.find(b) for b in ("Bloc VibeDiff", "Bloc recettes", "Bloc cinéma")) if i >= 0
    )
    assert sum(b in cv.html for b in ("Bloc VibeDiff", "Bloc recettes", "Bloc cinéma")) == 2


def test_appel_contraint_avec_les_options_d_ecriture(dossier):
    ollama = Ollama(_ok())
    _generer(ollama, dossier)
    corps = ollama.corps[0]
    assert corps["format"]["properties"]["accroche"]["type"] == "string"
    assert corps["model"] == cfg.llm.ecriture.modele
    assert corps["options"] == {
        "temperature": cfg.llm.ecriture.temperature,
        "num_ctx": cfg.llm.ecriture.num_ctx,
    }


def test_prompt_sans_donnee_personnelle_ni_url(dossier):
    ollama = Ollama(_ok())
    _generer(ollama, dossier, texte="Rust. Contact rh@exemple.test 06 98 76 54 32")
    prompt = " ".join(m["content"] for m in ollama.corps[0]["messages"])
    for interdit in ("http", "@", "06 12", "06 98", "Jeanne", "Bloc VibeDiff"):
        assert interdit not in prompt
    assert "Rust, Tree-Sitter" in prompt  # description des projets retenus


@pytest.mark.parametrize(
    "mauvaise",
    [
        "pas du JSON",
        json.dumps({"autre": "x"}),
        _ok("Trop court."),
        _ok("a" * 900),
        _ok(" ".join(["Une phrase assez longue pour compter ici."] * 6)),  # six phrases
        _ok(HOOK.replace("des outils concrets", "des applications Angular et COBOL")),  # inventé
    ],
)
def test_reponse_inutilisable_second_essai_puis_accroche_du_gabarit(dossier, mauvaise):
    ollama = Ollama(mauvaise, mauvaise)
    cv = _generer(ollama, dossier)
    assert len(ollama.corps) == 2
    assert cv.accroche_repli and "Accroche écrite à la main." in cv.html
    assert cv.projets[0] == "VibeDiff"


def test_second_essai_reussi(dossier):
    ollama = Ollama("pas du JSON", _ok())
    assert not _generer(ollama, dossier).accroche_repli


def test_delai_depasse_compte_comme_un_essai(dossier):
    ollama = Ollama(httpx.ReadTimeout("t"), _ok())
    assert not _generer(ollama, dossier).accroche_repli


def test_une_technologie_du_profil_ou_du_gabarit_est_permise(dossier):
    texte = HOOK.replace("des outils concrets", "des outils en Java et React")
    assert not _generer(Ollama(_ok(texte)), dossier).accroche_repli


def test_ollama_arrete(dossier):
    with pytest.raises(OllamaIndisponible):
        _generer(Ollama(httpx.ConnectError("c")), dossier)


@pytest.mark.parametrize(
    ("piste", "attendu"),
    [(Piste.STAGE, "Recherche de stage"), (Piste.ALTERNANCE, "Recherche d&#x27;alternance")],
)
def test_ligne_de_recherche_selon_la_piste(dossier, piste, attendu):
    assert attendu in _generer(Ollama(_ok()), dossier, piste=piste).html


def test_moins_de_deux_projets_au_catalogue(dossier):
    (dossier / "liens.md").write_text("projet VibeDiff: https://x.test | Rust\n", encoding="utf-8")
    with pytest.raises(ErreurCv, match="catalogue"):
        _generer(Ollama(), dossier)


def test_stage_accroche_fixe_sans_modele(dossier):
    ollama = Ollama()
    cv = _generer(ollama, dossier, piste=Piste.STAGE)
    assert "curieux, motivé et passionné" in cv.html and not cv.accroche_repli
    assert not ollama.corps
