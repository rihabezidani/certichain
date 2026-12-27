# variables.tf : les valeurs qui peuvent changer d'un étudiant à l'autre

variable "region" {
  description = "Une seule région pour tout le TP"
  type        = string
  default     = "us-east-1"
}

variable "projet" {
  description = "Préfixe des noms de ressources"
  type        = string
  default     = "certichain"
}

variable "mon_ip" {
  description = "Votre adresse IP publique, seule autorisée en SSH (format x.x.x.x/32)"
  type        = string

  # refuse une valeur trop large comme 0.0.0.0/0
  validation {
    condition     = can(regex("^[0-9]{1,3}(\\.[0-9]{1,3}){3}/32$", var.mon_ip))
    error_message = "mon_ip doit être une seule adresse IPv4 suivie de /32, par exemple 203.0.113.10/32."
  }
}

variable "suffixe" {
  description = "Suffixe unique du bucket S3 (par exemple vos initiales) : un nom de bucket est unique au monde"
  type        = string
  default     = "tp7"
}

variable "image_web" {
  description = "Image Docker de CertiChain publiée sur Docker Hub (compte/certichain-web:tag)"
  type        = string

  # interdit le tag « latest » : on déploie toujours une version précise
  validation {
    condition     = !endswith(var.image_web, ":latest") && length(split(":", var.image_web)) == 2
    error_message = "image_web doit avoir un tag précis, par exemple moncompte/certichain-web:v4.0 (pas latest)."
  }
}

variable "localstack" {
  description = "true = simulation LocalStack (le profil IAM n'est pas accroché à la VM) ; false = vrai AWS"
  type        = bool
  default     = true
}

# Noms calculés une seule fois, réutilisés dans iam.tf, s3.tf et logs.tf
locals {
  bucket_pdf  = "${var.projet}-pdf-${var.suffixe}"
  groupe_logs = "/${var.projet}/app"
  chemin_ssm  = "/${var.projet}/"
}