# controllers/admin_controller.py : l'espace administrateur de CertiChain
# Version de départ du TP 3 : ce fichier contient volontairement des failles de sécurité à trouver.
from flask import Blueprint, redirect, render_template, request, session, url_for

from models.attestation import Attestation

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")   # toutes les adresses commencent par /admin

ADMIN_PASSWORD = "admin123"                                     # mot de passe de l'administrateur


@admin_bp.route("/connexion", methods=["GET", "POST"])
def connexion():
    erreur = None
    if request.method == "POST":
        if request.form["mot_de_passe"] == ADMIN_PASSWORD:      # bon mot de passe
            session["admin"] = True                             # on retient la connexion dans la session
            return redirect(url_for("admin.tableau"))
        erreur = "Mot de passe incorrect"
    return render_template("admin_connexion.html", erreur=erreur)


@admin_bp.route("/")
def tableau():
    if not session.get("admin"):                                # pas connecté : vers la page de connexion
        return redirect(url_for("admin.connexion"))
    return render_template("admin.html", attestations=Attestation.lister())


@admin_bp.route("/supprimer/<identifiant>")
def supprimer(identifiant):
    Attestation.supprimer(identifiant)
    return redirect(url_for("admin.tableau"))


@admin_bp.route("/deconnexion")
def deconnexion():
    session.clear()                                             # oublie la connexion
    return redirect(url_for("attestation.liste"))
