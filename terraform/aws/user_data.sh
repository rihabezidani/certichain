#!/bin/bash
# user_data.sh : exécuté une seule fois, au premier démarrage de la VM
# Aucun secret ici : n'importe qui ayant accès à la console peut lire ce script.
# Les secrets seront lus dans SSM Parameter Store (partie 4).
set -eu

# 1. Installer Docker
apt-get update -y
apt-get install -y docker.io
systemctl enable --now docker

# 2. Un réseau privé pour les deux conteneurs
docker network create certichain

# 3. Redis, la base de CertiChain
docker run -d --name redis --network certichain --restart unless-stopped redis:7-alpine

# 4. CertiChain, publiée sur le port 80 de la VM
#    (5000 = port de Flask dans l'image : vérifiez EXPOSE dans le Dockerfile)
docker run -d --name web --network certichain --restart unless-stopped \
  -e REDIS_HOST=redis \
  -p 80:5000 \
  ${image_web}