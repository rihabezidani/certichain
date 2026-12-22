# controllers/attestation_controller.py : le CONTRÔLEUR — reçoit chaque requête, demande au Modèle, choisit la Vue
import redis
from flask import Blueprint, Response, redirect, render_template, request, url_for
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

from models.attestation import Attestation   # le Modèle

# Un Blueprint regroupe des routes ; app.py le branche sur l'application
attestation_bp = Blueprint("attestation", __name__)

# --- TP 5 : les compteurs lus par Prometheus (un compteur ne fait que monter) ---
ATTESTATIONS_EMISES = Counter(
    "attestations_emises",                       # publié sous le nom attestations_emises_total
    "Nombre d'attestations émises avec succès",
)
VERIFICATIONS = Counter(
    "verifications",                             # publié sous le nom verifications_total
    "Nombre de vérifications, par résultat",
    ["resultat"],                                # l'étiquette : authentique ou inconnue
)
VERIFICATIONS.labels(resultat="authentique")     # les deux séries existent dès le démarrage, à 0
VERIFICATIONS.labels(resultat="inconnue")        # (sinon increase() rate la toute première hausse)


@attestation_bp.route("/")
def accueil():
    return redirect(url_for("attestation.liste"))          # nom complet : blueprint.fonction


@attestation_bp.route("/emettre", methods=["GET", "POST"])
def emettre():
    if request.method == "POST":
        Attestation.creer(                                  # le Modèle enregistre
            nom=request.form["nom"],
            formation=request.form["formation"],
            date_fin=request.form["date_fin"],
            mention=request.form["mention"],
        )
        ATTESTATIONS_EMISES.inc()                           # TP 5 : +1, seulement si l'émission a réussi
        return redirect(url_for("attestation.liste"))
    return render_template("emettre.html")                  # la Vue : le formulaire


@attestation_bp.route("/attestations")
def liste():
    return render_template("attestations.html", attestations=Attestation.lister())


@attestation_bp.route("/verifier/<identifiant>")
def verifier(identifiant):
    attestation = Attestation.trouver(identifiant)          # None si inconnue
    resultat = "authentique" if attestation else "inconnue"
    VERIFICATIONS.labels(resultat=resultat).inc()           # TP 5 : +1 dans la bonne série
    code = 200 if attestation else 404
    return render_template("verifier.html", identifiant=identifiant, attestation=attestation), code


@attestation_bp.route("/health")
def health():
    return {"status": "ok"}


@attestation_bp.route("/metrics")
def metrics():
    """TP 5 : tous les compteurs, au format texte que Prometheus sait lire."""
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)


@attestation_bp.app_errorhandler(redis.exceptions.ConnectionError)
def redis_indisponible(erreur):
    return render_template("erreur.html"), 503