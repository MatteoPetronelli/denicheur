import pytest

from denicheur.pipeline.diplome import diplome_trop_eleve


@pytest.mark.parametrize(
    "texte", ["Bac+5", "Bac +4", "bac + 5", "Master 2", "M2", "Niveau Master", "École d'ingénieur"]
)
def test_diplome_eleve(texte):
    assert diplome_trop_eleve(f"Profil recherché : {texte} en informatique")


@pytest.mark.parametrize(
    "texte", ["Bac+3 à Bac+5", "Bac +3/+5", "Licence ou Master 1", "Scrum Master", "Master Data", "", "Bac+2"]
)
def test_diplome_acceptable(texte):
    assert not diplome_trop_eleve(texte)
