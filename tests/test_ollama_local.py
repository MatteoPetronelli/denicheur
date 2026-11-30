"""Cycle de vie d'Ollama : démarré à la demande, arrêté après usage, jamais une instance déjà lancée."""

import httpx
import pytest

from denicheur import ollama_local
from denicheur.ollama_local import ollama_actif

URL = "http://localhost:11434"


class Faux:
    """Remplace httpx.get, subprocess.Popen, subprocess.run et shutil.which."""

    def __init__(self, monkeypatch, *, pret_au_depart, exe="C:/ollama.exe", repond_apres_lancement=True):
        self.pret = pret_au_depart
        self.repond_apres_lancement = repond_apres_lancement
        self.lances: list[list[str]] = []
        self.arrets: list[list[str]] = []
        monkeypatch.setattr(httpx, "get", self._get)
        monkeypatch.setattr(ollama_local.subprocess, "Popen", self._popen)
        monkeypatch.setattr(ollama_local.subprocess, "run", self._run)
        monkeypatch.setattr(ollama_local.shutil, "which", lambda _nom: exe)
        monkeypatch.setattr(ollama_local.os.path, "isfile", lambda _p: False)
        monkeypatch.setattr(ollama_local.time, "sleep", lambda _s: None)

    def _get(self, url, **_kw):
        if not self.pret:
            raise httpx.ConnectError("arrêté")
        return httpx.Response(200, request=httpx.Request("GET", url))

    def _popen(self, cmd, **_kw):
        self.lances.append(cmd)
        self.pret = self.repond_apres_lancement
        return type("P", (), {"pid": 4242})()

    def _run(self, cmd, **_kw):
        self.arrets.append(cmd)
        self.pret = False


def test_instance_deja_lancee_laissee_intacte(monkeypatch):
    faux = Faux(monkeypatch, pret_au_depart=True)
    with ollama_actif(URL):
        pass
    assert faux.lances == [] and faux.arrets == []


def test_demarre_puis_arrete_avec_les_sous_processus(monkeypatch):
    faux = Faux(monkeypatch, pret_au_depart=False)
    with ollama_actif(URL):
        assert faux.lances == [["C:/ollama.exe", "serve"]]
        assert faux.arrets == []
    assert faux.arrets == [["taskkill", "/PID", "4242", "/T", "/F"]]


def test_arrete_meme_si_le_bloc_leve(monkeypatch):
    faux = Faux(monkeypatch, pret_au_depart=False)
    with pytest.raises(RuntimeError), ollama_actif(URL):
        raise RuntimeError("échec")
    assert len(faux.arrets) == 1


def test_executable_introuvable_sans_erreur(monkeypatch):
    faux = Faux(monkeypatch, pret_au_depart=False, exe=None)
    with ollama_actif(URL):
        pass
    assert faux.lances == [] and faux.arrets == []


def test_ollama_trop_lent_arrete_et_laisse_continuer(monkeypatch):
    faux = Faux(monkeypatch, pret_au_depart=False, repond_apres_lancement=False)
    with ollama_actif(URL):
        pass
    assert len(faux.lances) == 1 and len(faux.arrets) == 1
