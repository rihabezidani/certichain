"""stockage_pdf.py : fabrique le PDF d'une attestation et le range dans S3.

- generer_pdf()    : le PDF, en mémoire (reportlab)
- deposer_pdf()    : envoi dans s3://<bucket>/attestations/<identifiant>.pdf, chiffré AES256
- url_temporaire() : lien de téléchargement signé, valable 5 minutes

Le bucket reste PRIVÉ : personne ne lit un PDF sans lien signé.
"""
import io
import os
import re
from datetime import datetime, timezone

import boto3
from botocore.config import Config
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

BUCKET = os.environ.get("BUCKET_PDF", "certichain-pdf-tp7")
PREFIXE = "attestations/"
DUREE_LIEN = 300  # secondes : 5 minutes
IDENTIFIANT_VALIDE = re.compile(r"^[A-Za-z0-9_-]{1,100}$")


def _client_s3(adresse=None):
    """Client S3. adresse = None : AWS_ENDPOINT_URL (LocalStack) ou le vrai AWS."""
    return boto3.client(
        "s3",
        endpoint_url=adresse or os.environ.get("AWS_ENDPOINT_URL"),
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )


def _cle(identifiant):
    """Nom du fichier dans le bucket. Refuse ../ et les caractères spéciaux."""
    if not IDENTIFIANT_VALIDE.match(str(identifiant)):
        raise ValueError("identifiant d'attestation invalide")
    return f"{PREFIXE}{identifiant}.pdf"


def generer_pdf(champs):
    """Fabrique le PDF d'une attestation. champs : dictionnaire {libellé: valeur}."""
    tampon = io.BytesIO()
    page = canvas.Canvas(tampon, pagesize=A4)
    largeur, hauteur = A4

    page.setFont("Helvetica-Bold", 22)
    page.drawString(60, hauteur - 90, "Attestation CertiChain")
    page.setFont("Helvetica", 10)
    page.drawString(60, hauteur - 110, "Attestation vérifiable - YaneCode Academy")
    page.line(60, hauteur - 120, largeur - 60, hauteur - 120)

    y = hauteur - 160
    for libelle, valeur in champs.items():
        page.setFont("Helvetica-Bold", 12)
        page.drawString(60, y, f"{libelle} :")
        page.setFont("Helvetica", 12)
        page.drawString(220, y, str(valeur)[:80])
        y -= 24

    page.setFont("Helvetica-Oblique", 9)
    date = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    page.drawString(60, 60, f"Document généré le {date}")
    page.showPage()
    page.save()
    return tampon.getvalue()


def deposer_pdf(identifiant, contenu):
    """Range le PDF dans le bucket, chiffré. Renvoie le nom du fichier (la clé S3)."""
    cle = _cle(identifiant)
    _client_s3().put_object(
        Bucket=BUCKET,
        Key=cle,
        Body=contenu,
        ContentType="application/pdf",
        ServerSideEncryption="AES256",
    )
    return cle


def url_temporaire(identifiant):
    """Lien signé valable 5 minutes.

    Signé avec l'adresse que verra le NAVIGATEUR (S3_URL_PUBLIQUE, par exemple
    http://localhost:4566), et non celle du réseau Docker (http://localstack:4566).
    """
    client = _client_s3(os.environ.get("S3_URL_PUBLIQUE"))
    return client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": BUCKET,
            "Key": _cle(identifiant),
            "ResponseContentDisposition": f'inline; filename="attestation-{identifiant}.pdf"',
        },
        ExpiresIn=DUREE_LIEN,
    )