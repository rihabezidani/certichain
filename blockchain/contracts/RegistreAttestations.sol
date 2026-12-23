// SPDX-License-Identifier: MIT
// RegistreAttestations.sol : le registre des empreintes d'attestations de CertiChain
pragma solidity ^0.8.28;

contract RegistreAttestations {
    // --- La fiche enregistrée pour chaque empreinte ---
    struct Fiche {
        uint256 emiseLe;    // date d'émission (en secondes) ; 0 = jamais émise
        bool revoquee;      // true si l'école a annulé l'attestation
    }

    // Le propriétaire (l'école) : le compte qui a déployé le contrat. immutable = ne change plus jamais
    address public immutable proprietaire;

    // Le registre : une empreinte SHA-256 (32 octets) donne une fiche
    mapping(bytes32 empreinte => Fiche fiche) private registre;

    // --- Les événements : le journal public de la blockchain ---
    event AttestationEmise(bytes32 indexed empreinte, uint256 date);
    event AttestationRevoquee(bytes32 indexed empreinte, uint256 date);

    // --- Les raisons d'un refus ---
    error PasLeProprietaire(address compte);
    error DejaEmise(bytes32 empreinte);
    error Inconnue(bytes32 empreinte);
    error DejaRevoquee(bytes32 empreinte);

    // Le contrôle d'accès : msg.sender est le compte qui signe la transaction
    modifier seulementProprietaire() {
        if (msg.sender != proprietaire) revert PasLeProprietaire(msg.sender);
        _;                                  // la suite de la fonction s'exécute ici
    }

    constructor() {
        proprietaire = msg.sender;          // celui qui déploie devient le propriétaire
    }

    // Enregistrer une empreinte : réservé à l'école
    function emettre(bytes32 empreinte) external seulementProprietaire {
        if (registre[empreinte].emiseLe != 0) revert DejaEmise(empreinte);
        registre[empreinte].emiseLe = block.timestamp;
        emit AttestationEmise(empreinte, block.timestamp);
    }

    // Annuler une empreinte : réservé à l'école. On n'efface rien, on marque
    function revoquer(bytes32 empreinte) external seulementProprietaire {
        if (registre[empreinte].emiseLe == 0) revert Inconnue(empreinte);
        if (registre[empreinte].revoquee) revert DejaRevoquee(empreinte);
        registre[empreinte].revoquee = true;
        emit AttestationRevoquee(empreinte, block.timestamp);
    }

    // Vérifier une empreinte : public et gratuit (view = lecture seule)
    function verifier(bytes32 empreinte) external view returns (bool existe, bool revoquee, uint256 date) {
        Fiche memory fiche = registre[empreinte];
        return (fiche.emiseLe != 0, fiche.revoquee, fiche.emiseLe);
    }
}