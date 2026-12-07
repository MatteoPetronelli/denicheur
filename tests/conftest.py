"""Fixtures partagées entre fichiers de tests."""

import contextlib

import pytest


@pytest.fixture
def profil(tmp_path):
    (tmp_path / "regles_ecriture.md").write_text("REGLES-SENTINELLE", encoding="utf-8")
    (tmp_path / "lettre_modele.md").write_text("MODELE-SENTINELLE", encoding="utf-8")
    (tmp_path / "profil.md").write_text("PROFIL-SENTINELLE", encoding="utf-8")
    (tmp_path / "cv_stage.md").write_text("CV-SECRET 06 13 72 02 11 moi@exemple.fr", encoding="utf-8")
    return tmp_path


@pytest.fixture(autouse=True)
def _sans_vrai_ollama(monkeypatch):
    """Les tests du bot ne doivent jamais démarrer ni arrêter un vrai Ollama."""
    monkeypatch.setattr("denicheur.telegram.bot.ollama_actif", lambda _url: contextlib.nullcontext())


@pytest.fixture(autouse=True)
def _sans_detection_de_jeu(monkeypatch):
    """Un jeu (ou une application Java) ouvert sur la machine ne doit pas reporter les runs de test."""
    monkeypatch.setattr("denicheur.__main__.jeu_en_cours", lambda _jeux: None)
