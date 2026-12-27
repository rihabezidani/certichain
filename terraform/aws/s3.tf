# s3.tf : le bucket qui range les PDF des attestations

# 1. Le bucket lui-même (son nom vient de locals, dans variables.tf)
resource "aws_s3_bucket" "pdf" {
  bucket        = local.bucket_pdf
  force_destroy = true # permet terraform destroy à la fin du TP, même s'il reste des PDF
}

# 2. Pas de « droits par fichier » (ACL) : seul le compte propriétaire décide
resource "aws_s3_bucket_ownership_controls" "pdf" {
  bucket = aws_s3_bucket.pdf.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

# 3. Interdiction totale de l'accès public : les 4 verrous fermés
resource "aws_s3_bucket_public_access_block" "pdf" {
  bucket                  = aws_s3_bucket.pdf.id
  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}

# 4. Chiffrement automatique de chaque fichier déposé
#trivy:ignore:AWS-0132 risque accepte : chiffrement AES256 gere par AWS, sans cle KMS payante pour le TP
resource "aws_s3_bucket_server_side_encryption_configuration" "pdf" {
  bucket = aws_s3_bucket.pdf.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# 5. Versioning : un PDF effacé ou écrasé peut être récupéré (utilisé en partie 6)
resource "aws_s3_bucket_versioning" "pdf" {
  bucket = aws_s3_bucket.pdf.id
  versioning_configuration {
    status = "Enabled"
  }
}