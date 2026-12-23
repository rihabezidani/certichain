# empreinte.py : calcule l'empreinte SHA-256 d'une attestation (TP 6, partie 1)
import hashlib
import json
import sys


def calculer(identifiant, nom, formation, date_fin, mention):
    """Même attestation = même texte = même empreinte. L'ordre des 5 champs ne change jamais."""
    texte = json.dumps([identifiant, nom, formation, date_fin, mention], ensure_ascii=False)
    return texte, hashlib.sha256(texte.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    # La mention est donnée dans la commande ; sans rien, on prend « Très bien »
    mention = sys.argv[1] if len(sys.argv) > 1 else "Très bien"
    texte, empreinte = calculer(
        "CC-2026-0001", "Apprenant Test", "Cloud, DevOps et DevSecOps", "2026-12-23", mention
    )
    print("Texte     :", texte)
    print("Empreinte :", empreinte)