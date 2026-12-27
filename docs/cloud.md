# CertiChain dans le cloud (TP 7)

Ce document explique comment CertiChain est déployée sur AWS, simulé en local avec LocalStack,
quelles règles de sécurité nous appliquons, et comment la même architecture se traduit sur Azure.

---

## 1. Le modèle de service : IaaS, PaaS, SaaS

| Modèle | Qui gère quoi | Exemple AWS | Exemple Azure |
|---|---|---|---|
| **IaaS** (infrastructure) | Le fournisseur gère le matériel ; nous gérons le système, Docker et l'application | EC2 | Virtual Machines |
| **PaaS** (plateforme) | Le fournisseur gère aussi le système ; nous livrons seulement le code ou l'image | Elastic Beanstalk, App Runner | App Service |
| **SaaS** (logiciel) | Tout est géré ; nous utilisons le service | WorkMail | Microsoft 365 |

**CertiChain est en IaaS** : nous louons une VM (EC2 `t3.micro`) et nous y installons Docker nous-mêmes.
C'est le modèle qui laisse le plus de contrôle, mais aussi le plus de responsabilités.

## 2. La responsabilité partagée

- **AWS est responsable de la sécurité DU cloud** : bâtiments, serveurs, réseau physique, hyperviseur.
- **Nous sommes responsables de la sécurité DANS le cloud** : pare-feu, droits IAM, chiffrement,
  secrets, mises à jour du système de la VM, code de l'application.

Une fuite due à un bucket public ou à une politique `"*"` est **notre** faute, pas celle d'AWS.

---

## 3. Les règles du compte

1. **Le compte root ne sert jamais au quotidien.** Il est protégé par une double authentification (MFA)
   et rangé. Le travail se fait avec des identités IAM ou IAM Identity Center.
2. **Aucune clé d'accès dans le code ni dans Git.** La VM utilise un rôle IAM ; le pipeline utilise des
   secrets GitHub. Les fichiers `.env`, `terraform.tfvars` et `terraform.tfstate` sont dans `.gitignore`.
3. **Moindre privilège.** Chaque identité reçoit seulement les actions dont elle a besoin, sur ses
   ressources à elle (voir `terraform/aws/iam.tf`).
4. **Une seule région** (`us-east-1`) pour tout le projet : on sait où sont les données.
5. **Tout est étiqueté** (`Projet = certichain`, `TP = TP7`) : on retrouve chaque ressource et son coût.
6. **Toute l'infrastructure est en code** (Terraform), relue et scannée (Trivy) avant chaque `apply`.
   Pas de clic dans la console pour créer une ressource.
7. **Alerte de budget** sur le vrai compte : un e-mail dès que la facture dépasse un seuil.
8. **On détruit ce qu'on n'utilise plus** (`terraform destroy`) : une ressource oubliée coûte et expose.

---

## 4. Ce que nous avons construit

| Ressource | Fichier | Protection appliquée |
|---|---|---|
| Réseau (VPC, sous-réseau public, passerelle, routes) | `reseau.tf` | Réseau isolé, une seule sortie vers Internet |
| Pare-feu de la VM | `reseau.tf` | HTTP (80) ouvert à tous, SSH (22) limité à une seule adresse `/32` |
| Rôle de la VM | `iam.tf` | Moindre privilège : 3 droits précis (PDF, secrets, journal) |
| VM EC2 `t3.micro` | `ec2.tf` | IMDSv2 obligatoire, disque chiffré, `user_data` sans secret |
| Secrets (4 paramètres) | `scripts/secrets-vers-ssm.ps1` | SSM Parameter Store en `SecureString` (chiffrés), jamais dans Git |
| Bucket des PDF | `s3.tf` | Privé (4 verrous), chiffré AES256, versionné, liens signés de 5 minutes |
| Journal et alarme | `logs.tf` | Conservation 30 jours, alarme à 3 attestations falsifiées en 5 minutes |

**Risques acceptés par écrit** (`#trivy:ignore` avec justification) :
adresse publique de la VM et sortie vers Internet (site web public), chiffrement AES256 plutôt qu'une clé KMS (coût).

---

## 5. Équivalences AWS / Azure

| Besoin de CertiChain | AWS (ce TP) | Azure |
|---|---|---|
| Réseau privé | VPC | Virtual Network (VNet) |
| Sous-réseau | Subnet | Subnet |
| Pare-feu de la VM | Security Group | Network Security Group (NSG) |
| Machine virtuelle | EC2 | Virtual Machines |
| Identité de la VM (sans clé) | Rôle IAM + Instance Profile | Managed Identity |
| Droits | Politique IAM | Azure RBAC (rôles) |
| Comptes et connexion | IAM / IAM Identity Center | Microsoft Entra ID |
| Secrets | SSM Parameter Store / Secrets Manager | Key Vault |
| Stockage des PDF | S3 (bucket) | Blob Storage (conteneur) |
| Lien de téléchargement temporaire | URL pré-signée | Jeton SAS |
| Historique des fichiers | Versioning S3 | Blob versioning |
| Journaux et alarmes | CloudWatch Logs / Alarms | Azure Monitor / Log Analytics |
| Journal des actions sur le compte | CloudTrail | Activity Log |
| Infrastructure en code | Terraform (provider `aws`) | Terraform (provider `azurerm`) ou Bicep |
| Registre d'images | ECR (nous : Docker Hub) | Azure Container Registry |

Les principes ne changent pas d'un fournisseur à l'autre : moindre privilège, pas de secret dans le code,
stockage privé et chiffré, journaux et alertes. Seuls les noms changent.

---

## 6. Le cloud hybride

Un **cloud hybride** combine des serveurs de l'école (sur place) et un cloud public, reliés de façon sécurisée.

**Exemple pour CertiChain :**
- **Sur place (école)** : la clé privée de l'école (`ECOLE_CLE_PRIVEE`), qui signe les attestations sur
  la blockchain, et la base des étudiants. Ces données sensibles ne quittent pas l'école.
- **Dans le cloud** : le site public de vérification, les PDF et les journaux. On profite de la
  disponibilité et de la montée en charge (période de remise des diplômes).
- **Le lien** : un tunnel chiffré (AWS Site-to-Site VPN ou Azure VPN Gateway) entre le réseau de l'école
  et le VPC, et une seule identité pour les administrateurs (fédération avec l'annuaire de l'école).

**Pourquoi hybride ?**
- Garder les données les plus sensibles sous son contrôle direct ;
- respecter la loi sur les données personnelles (au Maroc, la loi 09-08 et la CNDP ; en Europe, le RGPD) ;
- réutiliser les serveurs existants tout en profitant du cloud pour le service public.

**Ce que ça coûte en sécurité** : deux environnements à protéger, un tunnel à surveiller, des règles
identiques à maintenir des deux côtés.

---

## 7. Les limites de LocalStack (constatées pendant le TP)

LocalStack imite l'API d'AWS sur notre PC, gratuitement et sans risque. Mais ce n'est pas AWS :

| Constat pendant le TP | Conséquence |
|---|---|
| Les VM EC2 sont **simulées** (`EC2_VM_MANAGER: mock`) : rien ne démarre, le `user_data` n'est pas exécuté | On vérifie la configuration de la VM, pas son fonctionnement réel |
| Le service EC2 ne trouve pas le profil IAM créé par IAM | Le rôle est créé, mais accroché à la VM seulement sur le vrai AWS (`localstack = false`) |
| Le plan gratuit **n'applique pas** les politiques IAM | C'est le scan Trivy qui prouve le moindre privilège, pas un refus d'accès |
| Le filtre du journal **ne produit pas** de compteur | On envoie le compteur avec `put-metric-data` pour tester l'alarme |
| Les contrôles d'accès S3 sont plus souples | Sur AWS, une adresse non signée vers un bucket privé répond toujours `AccessDenied` |
| Au redémarrage, tout est **effacé** | On relance `terraform apply` puis `scripts/secrets-vers-ssm.ps1` |
| Pas de facture, pas de quotas, une latence nulle | Les coûts et les limites réelles ne sont pas testés |

**Conclusion** : LocalStack est excellent pour apprendre, écrire et tester l'infrastructure en code.
Avant la production, il faut un essai sur un vrai compte AWS.

---

## 8. Passer au vrai AWS : la liste de contrôle

- [ ] `localstack = false` dans `terraform.tfvars` (le rôle est accroché à la VM)
- [ ] Retirer les `endpoints` et les clés `test` de `provider.tf`
- [ ] Ranger l'état Terraform dans un bucket S3 chiffré avec verrouillage, au lieu de `terraform.tfstate` en local
- [ ] Ajouter une clé KMS pour S3 et pour les secrets, et retirer le `#trivy:ignore:AWS-0132`
- [ ] Brancher l'alarme sur une notification (SNS vers un e-mail)
- [ ] Remplacer l'accès SSH (port 22) par SSM Session Manager : plus aucun port d'administration ouvert
- [ ] Activer CloudTrail sur le compte, et une alerte de budget
- [ ] Mettre `CERTICHAIN_SSM=1` dans l'environnement de la VM, pour que l'application lise SSM avec son rôle