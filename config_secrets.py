"""config_secrets.py : charge les secrets de CertiChain depuis AWS SSM Parameter Store.

Actif seulement dans le cloud :
- AWS_ENDPOINT_URL est défini (LocalStack, via compose.cloud.yaml),
- ou CERTICHAIN_SSM=1 (vrai AWS, où la VM utilise son rôle IAM).
Sinon (poste local, tests pytest), rien ne change : les valeurs viennent du .env.

Importé en PREMIER dans app.py, pour que les secrets soient en place avant la configuration de Flask.
Les valeurs ne sont jamais écrites dans les journaux : seulement les noms.
"""
import os

NOMS = ("SECRET_KEY", "ADMIN_PASSWORD", "ECOLE_CLE_PRIVEE", "CONTRAT_ADRESSE")
CHEMIN = os.environ.get("SSM_CHEMIN", "/certichain/")


def charger_secrets_ssm():
    """Copie chaque secret SSM dans os.environ. Renvoie le nombre de secrets chargés."""
    if not os.environ.get("AWS_ENDPOINT_URL") and os.environ.get("CERTICHAIN_SSM") != "1":
        return 0

    import boto3
    from botocore.exceptions import ClientError

    ssm = boto3.client("ssm")
    charges = 0
    for nom in NOMS:
        try:
            # Un appel par secret : le rôle de la VM autorise ssm:GetParameter sur /certichain/*
            reponse = ssm.get_parameter(Name=f"{CHEMIN}{nom}", WithDecryption=True)
        except ClientError as erreur:
            if erreur.response["Error"]["Code"] == "ParameterNotFound":
                print(f"[secrets] absent de SSM : {CHEMIN}{nom}", flush=True)
                continue
            raise
        os.environ[nom] = reponse["Parameter"]["Value"]
        charges += 1

    print(f"[secrets] {charges}/{len(NOMS)} secrets charges depuis SSM ({CHEMIN})", flush=True)
    return charges


charger_secrets_ssm()