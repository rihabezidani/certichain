// test/RegistreAttestations.js : les tests automatiques du contrat (npx hardhat test)
import { expect } from "chai";
import { network } from "hardhat";

const { ethers } = await network.create();                    // une blockchain de test, en mémoire

const EMPREINTE = ethers.sha256(ethers.toUtf8Bytes("attestation de test"));

describe("RegistreAttestations", function () {
  let registre, ecole, pirate;

  beforeEach(async function () {                               // avant chaque test : un contrat tout neuf
    [ecole, pirate] = await ethers.getSigners();               // compte 0 = l'école, compte 1 = un inconnu
    registre = await ethers.deployContract("RegistreAttestations", ecole);
  });

  it("l'école émet une empreinte : elle existe", async function () {
    await expect(registre.emettre(EMPREINTE)).to.emit(registre, "AttestationEmise");
    const fiche = await registre.verifier(EMPREINTE);
    expect(fiche.existe).to.equal(true);
    expect(fiche.revoquee).to.equal(false);
    expect(fiche.date).to.be.greaterThan(0n);
  });

  it("une empreinte jamais émise n'existe pas", async function () {
    const fiche = await registre.verifier(EMPREINTE);
    expect(fiche.existe).to.equal(false);
  });

  it("l'école révoque une empreinte : elle est révoquée", async function () {
    await registre.emettre(EMPREINTE);
    await expect(registre.revoquer(EMPREINTE)).to.emit(registre, "AttestationRevoquee");
    const fiche = await registre.verifier(EMPREINTE);
    expect(fiche.existe).to.equal(true);
    expect(fiche.revoquee).to.equal(true);
  });

  it("un compte qui n'est pas l'école ne peut pas émettre", async function () {
    await expect(registre.connect(pirate).emettre(EMPREINTE))
      .to.be.revertedWithCustomError(registre, "PasLeProprietaire");
    expect((await registre.verifier(EMPREINTE)).existe).to.equal(false);
  });

  it("un compte qui n'est pas l'école ne peut pas révoquer", async function () {
    await registre.emettre(EMPREINTE);
    await expect(registre.connect(pirate).revoquer(EMPREINTE))
      .to.be.revertedWithCustomError(registre, "PasLeProprietaire");
    expect((await registre.verifier(EMPREINTE)).revoquee).to.equal(false);
  });
});