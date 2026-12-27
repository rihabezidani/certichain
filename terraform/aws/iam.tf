# iam.tf : le rôle de la VM, au moindre privilège
# La VM reçoit seulement les droits dont CertiChain a besoin, sur SES ressources.

# Le compte AWS courant (000000000000 dans LocalStack)
data "aws_caller_identity" "courant" {}

# 1. Qui peut porter ce rôle ? Seulement le service EC2 (nos VM)
data "aws_iam_policy_document" "confiance_ec2" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "vm" {
  name               = "${var.projet}-vm"
  description        = "Role de la VM CertiChain : PDF S3, secrets SSM, journaux"
  assume_role_policy = data.aws_iam_policy_document.confiance_ec2.json
}

# 2. Que peut faire ce rôle ? Trois droits précis, rien d'autre
data "aws_iam_policy_document" "droits_vm" {
  # Déposer et relire les PDF, seulement dans le dossier attestations/ de NOTRE bucket
  statement {
    sid       = "PdfDansLeBucket"
    actions   = ["s3:PutObject", "s3:GetObject"]
    resources = ["arn:aws:s3:::${local.bucket_pdf}/attestations/*"]
  }

  # Lire les secrets, seulement ceux qui commencent par /certichain/
  statement {
    sid       = "LireSesSecrets"
    actions   = ["ssm:GetParameter", "ssm:GetParametersByPath"]
    resources = ["arn:aws:ssm:${var.region}:${data.aws_caller_identity.courant.account_id}:parameter${local.chemin_ssm}*"]
  }

  # Écrire dans SON journal CloudWatch, pas dans les autres
  statement {
    sid       = "EcrireSonJournal"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["arn:aws:logs:${var.region}:${data.aws_caller_identity.courant.account_id}:log-group:${local.groupe_logs}:*"]
  }
}

resource "aws_iam_policy" "vm" {
  name        = "${var.projet}-vm-droits"
  description = "Moindre privilege pour la VM CertiChain"
  policy      = data.aws_iam_policy_document.droits_vm.json
}

resource "aws_iam_role_policy_attachment" "vm" {
  role       = aws_iam_role.vm.name
  policy_arn = aws_iam_policy.vm.arn
}

# 3. Le « badge » que l'on accroche à la VM pour lui donner ce rôle (utilisé en partie 3)
resource "aws_iam_instance_profile" "vm" {
  name = "${var.projet}-vm"
  role = aws_iam_role.vm.name
}