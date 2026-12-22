# tests/test_app.py : les tests automatiques de CertiChain (lancés par pytest, à chaque push)
import os
import re
import secrets

import fakeredis
import pytest

# L'application lit ces deux valeurs au démarrage : on en fabrique des jetables, au hasard
os.environ.setdefault("SECRET_KEY", secrets.token_hex(32))
os.environ.setdefault("ADMIN_PASSWORD", secrets.token_hex(16))

import models.attestation as modele      # noqa: E402  (importé après les variables d'environnement)
from app import app                       # noqa: E402
from models.attestation import Attestation  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    """Un navigateur de test, branché sur un faux Redis vide pour chaque test."""
    monkeypatch.setattr(modele, "db", fakeredis.FakeRedis(decode_responses=True))
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def jeton_csrf(client, adresse):
    """Ouvre le formulaire et récupère le jeton CSRF caché dans la page."""
    page = client.get(adresse).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)


# 1. Émettre une attestation : on revient sur la liste, et l'attestation y figure
def test_emission_renvoie_vers_la_liste(client):
    reponse = client.post("/emettre", data={
        "csrf_token": jeton_csrf(client, "/emettre"),
        "nom": "Apprenant Test",
        "formation": "Cloud, DevOps et DevSecOps",
        "date_fin": "2026-12-18",
        "mention": "Bien",
    })
    assert reponse.status_code == 302
    assert reponse.headers["Location"].endswith("/attestations")
    assert "Apprenant Test" in client.get("/attestations").get_data(as_text=True)


# 2. Vérifier un identifiant connu : la page dit que l'attestation est authentique
def test_verification_identifiant_connu(client):
    attestation = Attestation.creer("Apprenant Test", "DevSecOps", "2026-12-18", "Bien")
    reponse = client.get(f"/verifier/{attestation.identifiant}")
    assert reponse.status_code == 200
    assert "Attestation trouvée" in reponse.get_data(as_text=True)


# 3. Vérifier un identifiant inconnu : 404
def test_verification_identifiant_inconnu(client):
    reponse = client.get("/verifier/CC-2026-9999")
    assert reponse.status_code == 404
    assert "Attestation inconnue" in reponse.get_data(as_text=True)


# 4. /admin/ sans connexion : renvoi vers la page de connexion
def test_admin_sans_connexion(client):
    reponse = client.get("/admin/")
    assert reponse.status_code == 302
    assert reponse.headers["Location"].endswith("/admin/connexion")


# 5. Un formulaire POST sans jeton CSRF est refusé
def test_formulaire_sans_jeton_refuse(client):
    reponse = client.post("/emettre", data={
        "nom": "Pirate", "formation": "X", "date_fin": "2026-12-18", "mention": "Bien",
    })
    assert reponse.status_code == 400


# 6. (TP 5, partie 5) /metrics répond et publie le compteur des émissions
def test_metrics_publie_les_compteurs(client):
    reponse = client.get("/metrics")
    texte = reponse.get_data(as_text=True)
    assert reponse.status_code == 200
    assert "attestations_emises_total" in texte
    assert 'verifications_total{resultat="inconnue"}' in texte