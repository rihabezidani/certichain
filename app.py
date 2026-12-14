# app.py : le point d'entrée — crée l'application et assemble Modèle, Vue et Contrôleur
import os
import socket

from flask import Flask

from controllers.admin_controller import admin_bp               # le CONTRÔLEUR de l'espace administrateur
from controllers.attestation_controller import attestation_bp   # le CONTRÔLEUR des attestations

app = Flask(__name__, template_folder="views")   # les VUES sont rangées dans views/
app.secret_key = "dev"                           # clé qui signe le cookie de session
app.register_blueprint(attestation_bp)           # branche les routes du contrôleur
app.register_blueprint(admin_bp)                 # branche les routes /admin


# --- Informations affichées en bas de chaque page ---
@app.context_processor
def infos():
    return {"version": os.getenv("APP_VERSION", "dev"), "machine": socket.gethostname()}


# --- Lancement direct avec : python app.py ---
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
