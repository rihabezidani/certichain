# CertiChain – Analyse des menaces (STRIDE)

Version 2.0 · Groupe : <noms des membres du groupe>

Avant de chercher les failles dans le code, on imagine comment un pirate pourrait attaquer CertiChain.
STRIDE donne six questions, une par lettre. Pour chacune : une menace concrète, sa gravité et une protection.

## 1. Ce qu'on protège

| Élément | Pourquoi il compte |
| --- | --- |
| Les attestations (Redis) | Une fausse attestation ou une attestation effacée détruit la confiance |
| L'espace administrateur (`/admin`) | Il permet de supprimer des attestations |
| Les secrets (`SECRET_KEY`, mot de passe admin, jeton Docker Hub) | Celui qui les a peut tout faire |
| La page publique `/verifier` | C'est elle qu'un employeur consulte |

## 2. Le tableau STRIDE

| Lettre | Menace pour CertiChain | Gravité | Protection |
| --- | --- | --- | --- |
| S – Usurpation (Spoofing) | Se faire passer pour l'administrateur en devinant son mot de passe (essais en boucle) | Haute | Mot de passe solide dans `.env`, limite de 5 essais par minute |
| T – Falsification (Tampering) | Modifier une attestation directement dans Redis, ou glisser un script dans le nom (XSS) | Haute | Redis non exposé sur Internet, échappement automatique de Jinja (pas de `\|safe`) ; au TP 6, empreinte sur la blockchain |
| R – Répudiation (Repudiation) | Un administrateur supprime une attestation puis nie l'avoir fait | Moyenne | Journal des actions : qui, quoi, quand (TP 5) |
| I – Fuite d'information (Information disclosure) | Le mode debug affiche le code et des secrets en cas d'erreur ; un secret est poussé sur GitHub | Haute | Debug désactivé (Gunicorn), secrets dans `.env` jamais versionné, `.env.example` seulement |
| D – Déni de service (Denial of service) | Envoyer des milliers de requêtes pour rendre le site indisponible | Moyenne | Limite de requêtes, 3 Pods web dans Kubernetes |
| E – Élévation de privilège (Elevation of privilege) | Supprimer une attestation sans être administrateur, en tapant directement l'adresse `/admin/supprimer/...` | Haute | Contrôle de connexion sur chaque route admin, suppression en `POST` avec jeton anti-CSRF |

## 3. Deux questions

**Comment un pirate pourrait-il créer une fausse attestation ?**
Aujourd'hui, la page `/emettre` est ouverte à tout le monde : n'importe qui peut émettre une attestation.
Il pourrait aussi écrire directement dans Redis si la base était accessible depuis l'extérieur.
Protections : réserver l'émission à l'administrateur connecté, ne jamais exposer Redis, et au TP 6 enregistrer l'empreinte de chaque vraie attestation sur une blockchain.

**Comment pourrait-il supprimer une vraie attestation ?**
En appelant l'adresse de suppression sans être connecté, si aucun contrôle n'est fait.
Ou en piégeant un administrateur connecté avec un lien ou un formulaire caché (attaque CSRF).
Protections : contrôle de connexion, suppression en `POST` uniquement, jeton anti-CSRF dans chaque formulaire.

## 4. Bilan

- 6 menaces identifiées, dont 4 de gravité haute.
- Les failles hautes seront recherchées dans le code aux parties 4, 5 et 6, puis corrigées à la partie 7.