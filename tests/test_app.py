# tests/test_app.py : les tests automatiques de CertiChain (lancés par pytest, à chaque push)
# Les fixtures « client » et « admin » sont dans tests/conftest.py
import re

import models.attestation as modele
from models import blockchain
from models.attestation import Attestation


def jeton_csrf(client, adresse):
    """Ouvre le formulaire et récupère le jeton CSRF caché dans la page."""
    page = client.get(adresse).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)


# 1. Émettre une attestation : on revient sur la liste, et l'attestation y figure
def test_emission_renvoie_vers_la_liste(admin):
    reponse = admin.post("/emettre", data={
        "csrf_token": jeton_csrf(admin, "/emettre"),
        "nom": "Apprenant Test",
        "formation": "Cloud, DevOps et DevSecOps",
        "date_fin": "2026-12-18",
        "mention": "Bien",
    })
    assert reponse.status_code == 302
    assert reponse.headers["Location"].endswith("/attestations")
    assert "Apprenant Test" in admin.get("/attestations").get_data(as_text=True)


# 2. Vérifier un identifiant connu : la page dit que l'attestation est authentique
def test_verification_identifiant_connu(client):
    attestation = Attestation.creer("Apprenant Test", "DevSecOps", "2026-12-18", "Bien")
    reponse = client.get(f"/verifier/{attestation.identifiant}")
    assert reponse.status_code == 200
    assert "Attestation authentique" in reponse.get_data(as_text=True)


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


# 7. (TP 6) /emettre est réservée à l'école : sans connexion, renvoi vers la page de connexion
def test_emettre_sans_connexion(client):
    reponse = client.get("/emettre")
    assert reponse.status_code == 302
    assert reponse.headers["Location"].endswith("/admin/connexion")


# 8. (TP 6) La fraude : la mention est changée dans Redis, sans passer par l'application
def test_mention_modifiee_est_falsifiee(client):
    a = Attestation.creer("Apprenant Test", "DevSecOps", "2026-12-23", "Assez bien")
    modele.db.hset(f"attestation:{a.identifiant}", "mention", "Très bien")
    assert "Attestation falsifiée" in client.get(f"/verifier/{a.identifiant}").get_data(as_text=True)


# 9. (TP 6) Une vraie fiche recopiée sous un autre numéro est aussi une fraude
def test_fiche_recopiee_est_falsifiee(client):
    a = Attestation.creer("Apprenant Test", "DevSecOps", "2026-12-23", "Bien")
    modele.db.hset("attestation:CC-2026-0777", mapping=modele.db.hgetall(f"attestation:{a.identifiant}"))
    assert "Attestation falsifiée" in client.get("/verifier/CC-2026-0777").get_data(as_text=True)


# 10. (TP 6) Le bouton Révoquer ; une deuxième révocation est refusée par le contrat (409)
def test_bouton_revoquer(admin):
    a = Attestation.creer("Apprenant Test", "DevSecOps", "2026-12-23", "Bien")
    donnees = {"csrf_token": jeton_csrf(admin, "/admin/")}
    assert admin.post(f"/admin/revoquer/{a.identifiant}", data=donnees).status_code == 302
    assert "Attestation révoquée" in admin.get(f"/verifier/{a.identifiant}").get_data(as_text=True)
    assert admin.post(f"/admin/revoquer/{a.identifiant}", data=donnees).status_code == 409


# 11. (TP 6) Blockchain éteinte : 503, et jamais « falsifiée »
def test_blockchain_eteinte(client, monkeypatch):
    a = Attestation.creer("Apprenant Test", "DevSecOps", "2026-12-23", "Bien")

    def panne(empreinte):
        raise blockchain.BlockchainIndisponible("éteinte")

    monkeypatch.setattr(blockchain, "verifier", panne)
    reponse = client.get(f"/verifier/{a.identifiant}")
    assert reponse.status_code == 503
    assert "falsifiée" not in reponse.get_data(as_text=True)
