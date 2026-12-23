// scripts/deployer.js : dépose le contrat RegistreAttestations sur la blockchain et affiche son adresse
import { network } from "hardhat";

const { ethers } = await network.create();              // le réseau choisi avec --network
const [ecole] = await ethers.getSigners();              // le compte n° 0 du nœud : l'école

const registre = await ethers.deployContract("RegistreAttestations", ecole);
await registre.waitForDeployment();                     // attendre que le bloc soit créé

console.log("Propriétaire (école) :", await registre.proprietaire());
console.log("Adresse du contrat   :", await registre.getAddress());