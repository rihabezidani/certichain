# blockchain/Dockerfile : l'image de notre nœud blockchain de test
FROM node:26.15.1-slim

WORKDIR /blockchain
RUN chown node:node /blockchain

# Utilisateur sans droits (uid 1000), fourni par l'image Node.js
USER node

# Installer exactement les versions de package-lock.json
COPY --chown=node:node package.json package-lock.json ./
RUN npm ci

# Copier le contrat et le script, puis compiler : le compilateur Solidity est gardé dans l'image
COPY --chown=node:node hardhat.config.js ./
COPY --chown=node:node contracts/ contracts/
COPY --chown=node:node scripts/ scripts/
RUN npx hardhat compile

EXPOSE 8545

# Lancer le nœud ; 0.0.0.0 = accessible depuis les autres conteneurs
CMD ["npx", "hardhat", "node", "--hostname", "0.0.0.0"]