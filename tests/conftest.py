# tests/conftest.py : ce que tous les tests partagent (pytest lit ce fichier tout seul)
import os
import secrets

import fakeredis
import pytest

# L'application lit ces deux valeurs au démarrage : on en fabrique des jetables, au hasard
os.environ.setdefault("SECRET_KEY", secrets.token_hex(32))
os.environ.setdefault("ADMIN_PASSWORD", secrets.token_hex(16))

import models.attestation as modele      # noqa: E402  (importé après les variables d'environnement)
from app import app                       # noqa: E402
from models import blockchain             # noqa: E402


class FausseBlockchain:
    """TP 6 : un dictionnaire qui se comporte comme le contrat. Aucun nœud Hardhat n'est nécessaire."""

    def __init__(self):
        self.registre = {}                                     # empreinte -> révoquée ?

    def enregistrer(self, empreinte):
        if empreinte in self.registre:
            raise blockchain.OperationRefusee("déjà émise")
        self.registre[empreinte] = False

    def revoquer(self, empreinte):
        if self.registre.get(empreinte) is not False:          # inconnue ou déjà révoquée
            raise blockchain.OperationRefusee("inconnue ou déjà révoquée")
        self.registre[empreinte] = True

    def verifier(self, empreinte):
        existe = empreinte in self.registre
        return {"existe": existe, "revoquee": self.registre.get(empreinte, False),
                "date": "23/12/2026 10:00" if existe else None}


@pytest.fixture
def client(monkeypatch):
    """Un navigateur de test, avec un faux Redis et une fausse blockchain, vides pour chaque test."""
    monkeypatch.setattr(modele, "db", fakeredis.FakeRedis(decode_responses=True))
    fausse = FausseBlockchain()
    for nom in ("enregistrer", "revoquer", "verifier"):
        monkeypatch.setattr(blockchain, nom, getattr(fausse, nom))
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


@pytest.fixture
def admin(client):
    """Le même navigateur, déjà connecté comme administrateur."""
    with client.session_transaction() as session:
        session["admin"] = True
    return client
