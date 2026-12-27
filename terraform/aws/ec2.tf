# ec2.tf : la machine virtuelle qui fait tourner CertiChain

# L'image système de la VM : la plus récente proposée par Amazon
data "aws_ami" "systeme" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }
}

resource "aws_instance" "web" {
  ami           = data.aws_ami.systeme.id
  instance_type = "t3.micro" # 2 vCPU, 1 Go : la plus petite taille utile

  # Où : dans le sous-réseau public, derrière le pare-feu de la partie 1
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.web.id]

  # Avec quels droits : le rôle au moindre privilège de la partie 2.
  # LocalStack (EC2 simulé) ne trouve pas les profils IAM : on ne l'accroche que sur le vrai AWS.
  iam_instance_profile = var.localstack ? null : aws_iam_instance_profile.vm.name

  # Le script de démarrage, avec le nom de l'image Docker inséré dedans
  user_data = templatefile("${path.module}/user_data.sh", {
    image_web = var.image_web
  })

  # Sécurité 1 : IMDSv2 obligatoire (protège les droits du rôle contre le vol par SSRF)
  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required"
  }

  # Sécurité 2 : disque chiffré
  root_block_device {
    encrypted   = true
    volume_size = 8
    volume_type = "gp3"
  }

  tags = { Name = "${var.projet}-web" }
}