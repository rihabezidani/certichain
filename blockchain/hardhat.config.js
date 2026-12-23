// hardhat.config.js : la configuration de Hardhat 3 (compilateur, extensions, réseaux)
import { defineConfig } from "hardhat/config";
import hardhatEthers from "@nomicfoundation/hardhat-ethers";                         // parler au contrat en JavaScript
import hardhatMocha from "@nomicfoundation/hardhat-mocha";                           // lancer les tests
import hardhatChaiMatchers from "@nomicfoundation/hardhat-ethers-chai-matchers";     // vérifier « refusé », « événement émis »...

export default defineConfig({
  plugins: [hardhatEthers, hardhatMocha, hardhatChaiMatchers],
  solidity: "0.8.37",                      // version exacte du compilateur Solidity
  networks: {
    localhost: {                           // le nœud Hardhat du conteneur (partie 6)
      type: "http",
      chainType: "l1",
      url: "http://127.0.0.1:8545",
    },
  },
});