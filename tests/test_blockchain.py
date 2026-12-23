# tests/test_blockchain.py : models/blockchain.py avec un faux nœud, sans Hardhat (TP 6)
from unittest.mock import MagicMock

import pytest
from web3 import Web3
from web3.exceptions import ContractLogicError

from models import blockchain

EMPREINTE = "ab" * 32


@pytest.fixture
def faux_noeud(monkeypatch):
    w3, contrat = MagicMock(), MagicMock()
    w3.eth.account = Web3().eth.account                                         # la vraie signature
    w3.eth.get_transaction_count.return_value = 0
    w3.eth.wait_for_transaction_receipt.return_value = {"status": 1}
    contrat.get_function_by_name.return_value.return_value.build_transaction.return_value = {
        "to": "0x" + "11" * 20, "value": 0, "gas": 100000, "gasPrice": 1, "nonce": 0, "chainId": 31337, "data": "0x"}
    monkeypatch.setattr(blockchain, "connecter", lambda: (w3, contrat))
    monkeypatch.setenv("ECOLE_CLE_PRIVEE", Web3().eth.account.create().key.hex())   # clé jetable
    return w3, contrat


def test_enregistrer_et_revoquer_envoient_une_transaction(faux_noeud):
    w3, contrat = faux_noeud
    blockchain.enregistrer(EMPREINTE)
    blockchain.revoquer(EMPREINTE)
    assert [a.args[0] for a in contrat.get_function_by_name.call_args_list] == ["emettre", "revoquer"]
    assert w3.eth.send_raw_transaction.call_count == 2


def test_refus_du_contrat(faux_noeud):
    w3, contrat = faux_noeud
    w3.eth.wait_for_transaction_receipt.return_value = {"status": 0}
    with pytest.raises(blockchain.OperationRefusee):
        blockchain.enregistrer(EMPREINTE)
    contrat.get_function_by_name.return_value.return_value.build_transaction.side_effect = ContractLogicError("refus")
    with pytest.raises(blockchain.OperationRefusee):
        blockchain.enregistrer(EMPREINTE)


def test_verifier_lit_le_contrat(faux_noeud):
    _, contrat = faux_noeud
    contrat.functions.verifier.return_value.call.return_value = (True, False, 1798000000)
    fiche = blockchain.verifier(EMPREINTE)
    assert fiche["existe"] and not fiche["revoquee"] and fiche["date"]


def test_configuration_absente_ou_noeud_eteint(monkeypatch):
    monkeypatch.delenv("CONTRAT_ADRESSE", raising=False)
    monkeypatch.delenv("ECOLE_CLE_PRIVEE", raising=False)
    with pytest.raises(blockchain.BlockchainIndisponible):
        blockchain.verifier(EMPREINTE)
    with pytest.raises(blockchain.BlockchainIndisponible):
        blockchain.enregistrer(EMPREINTE)
    monkeypatch.setenv("CONTRAT_ADRESSE", "0x" + "11" * 20)
    monkeypatch.setenv("BLOCKCHAIN_URL", "http://127.0.0.1:9")                  # rien n'écoute sur ce port
    with pytest.raises(blockchain.BlockchainIndisponible):
        blockchain.verifier(EMPREINTE)
