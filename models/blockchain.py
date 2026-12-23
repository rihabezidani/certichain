# models/blockchain.py : le lien entre CertiChain et le contrat RegistreAttestations (TP 6)
import os
import threading
from datetime import datetime

from web3 import Web3
from web3.exceptions import ContractLogicError

# La « notice » du contrat (ABI) : ses 3 fonctions, leurs entrées et leurs sorties
ABI = [
    {"type": "function", "name": "emettre", "stateMutability": "nonpayable",
     "inputs": [{"name": "empreinte", "type": "bytes32"}], "outputs": []},
    {"type": "function", "name": "revoquer", "stateMutability": "nonpayable",
     "inputs": [{"name": "empreinte", "type": "bytes32"}], "outputs": []},
    {"type": "function", "name": "verifier", "stateMutability": "view",
     "inputs": [{"name": "empreinte", "type": "bytes32"}],
     "outputs": [{"name": "existe", "type": "bool"}, {"name": "revoquee", "type": "bool"},
                 {"name": "date", "type": "uint256"}]},
]

verrou = threading.Lock()                  # une seule transaction à la fois (Gunicorn a 4 threads)


class BlockchainIndisponible(Exception):
    """Le nœud ne répond pas, ou le contrat n'est pas déployé."""


class OperationRefusee(Exception):
    """Le contrat a refusé la transaction (déjà émise, inconnue, déjà révoquée...)."""


def connecter():
    """Ouvre la connexion et vérifie que le contrat est bien là."""
    adresse = os.getenv("CONTRAT_ADRESSE", "")
    if not adresse:
        raise BlockchainIndisponible("CONTRAT_ADRESSE est vide")
    url = os.getenv("BLOCKCHAIN_URL", "http://localhost:8545")
    try:
        w3 = Web3(Web3.HTTPProvider(url, request_kwargs={"timeout": 5}))
        adresse = Web3.to_checksum_address(adresse)
        # Sans ce contrôle, un contrat absent ferait passer toutes les attestations pour des fausses
        if not w3.eth.get_code(adresse):
            raise BlockchainIndisponible("aucun contrat à cette adresse")
    except (OSError, ValueError) as erreur:
        raise BlockchainIndisponible(str(erreur)) from erreur
    return w3, w3.eth.contract(address=adresse, abi=ABI)


def _envoyer(nom_fonction, empreinte):
    """Signe la transaction avec la clé de l'école, l'envoie, puis attend le bloc."""
    cle = os.getenv("ECOLE_CLE_PRIVEE", "")
    if not cle:
        raise BlockchainIndisponible("ECOLE_CLE_PRIVEE est vide")
    w3, contrat = connecter()
    ecole = w3.eth.account.from_key(cle)
    fonction = contrat.get_function_by_name(nom_fonction)(bytes.fromhex(empreinte))
    try:
        with verrou:
            transaction = fonction.build_transaction({
                "from": ecole.address,
                "nonce": w3.eth.get_transaction_count(ecole.address),   # numéro d'ordre de la transaction
            })
            signee = ecole.sign_transaction(transaction)
            recu = w3.eth.wait_for_transaction_receipt(
                w3.eth.send_raw_transaction(signee.raw_transaction), timeout=30)
    except ContractLogicError as erreur:
        raise OperationRefusee(str(erreur)) from erreur
    except OSError as erreur:
        raise BlockchainIndisponible(str(erreur)) from erreur
    if recu["status"] != 1:
        raise OperationRefusee("transaction annulée par le contrat")


def enregistrer(empreinte):
    """L'école inscrit l'empreinte d'une nouvelle attestation."""
    _envoyer("emettre", empreinte)


def revoquer(empreinte):
    """L'école annule une attestation déjà inscrite."""
    _envoyer("revoquer", empreinte)


def verifier(empreinte):
    """Lecture gratuite : renvoie existe, revoquee et la date d'inscription."""
    _, contrat = connecter()
    try:
        existe, revoquee, date = contrat.functions.verifier(bytes.fromhex(empreinte)).call()
    except OSError as erreur:
        raise BlockchainIndisponible(str(erreur)) from erreur
    return {
        "existe": existe,
        "revoquee": revoquee,
        "date": datetime.fromtimestamp(date).strftime("%d/%m/%Y %H:%M") if existe else None,
    }
