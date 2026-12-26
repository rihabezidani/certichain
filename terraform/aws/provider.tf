# provider.tf : Terraform parle à LocalStack au lieu du vrai AWS
terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region     = var.region
  access_key = "test" # clés factices acceptées par LocalStack
  secret_key = "test"

  skip_credentials_validation = true # ne pas vérifier les clés auprès d'AWS
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true # adresses S3 du type localhost:4566/bucket

  endpoints {
    ec2        = "http://localhost:4566"
    iam        = "http://localhost:4566"
    s3         = "http://localhost:4566"
    ssm        = "http://localhost:4566"
    logs       = "http://localhost:4566"
    cloudwatch = "http://localhost:4566"
    sts        = "http://localhost:4566"
  }

  # étiquettes ajoutées automatiquement à toutes les ressources
  default_tags {
    tags = {
      Projet = var.projet
      TP     = "TP7"
    }
  }
}