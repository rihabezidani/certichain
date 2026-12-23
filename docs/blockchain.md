# Quelle blockchain pour CertiChain ?

| Critère | Ethereum (public) | Hyperledger Fabric (permissionné) |
|---|---|---|
| Qui peut écrire ? | N'importe qui, en payant du gaz | Seulement les membres autorisés |
| Qui peut lire ? | Tout le monde | Les membres, ou un public choisi |
| Coût d'une écriture | Frais de gaz variables | Aucun frais par transaction |
| Qui fait tourner les nœuds ? | Des milliers d'inconnus | Les organisations membres |

## 1. Une seule école : Ethereum (public)

Si l'école fait tourner seule tous les nœuds, elle peut réécrire l'historique : il faut encore
lui faire confiance. Sur une blockchain publique, elle ne contrôle pas les nœuds. Un employeur
vérifie une attestation sans demander l'accord de l'école. En contrepartie, chaque émission
coûte du gaz.

## 2. Un réseau d'écoles marocaines : Hyperledger Fabric

- Les membres sont connus : chaque école a une identité et fait tourner un nœud.
- Aucune école ne peut modifier seule le registre partagé.
- Le ministère est observateur : il a un accès en lecture, sans droit d'émettre.
- Il n'y a pas de frais par transaction, donc le budget est prévisible.

Une page web publique permet aux employeurs de vérifier une attestation sans être membres.

## 3. Pourquoi un nœud Ethereum local (Hardhat) dans ce TP ?

Il est gratuit, démarre en quelques secondes et tient dans un seul conteneur. Fabric demande
plusieurs composants (autorités de certification, pairs, service d'ordonnancement). Les notions
apprises restent valables : empreinte, contrat, propriétaire, transaction.
Limite : un nœud local unique n'apporte aucune vraie garantie, il sert à apprendre.

## Règle commune

Seule l'empreinte va sur la blockchain, jamais le nom de l'apprenant : une donnée écrite
sur une blockchain ne peut plus être effacée.