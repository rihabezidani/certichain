# reseau.tf : le réseau de CertiChain dans le cloud

# 1. Le réseau privé (VPC) : un espace d'adresses isolé, rien qu'à nous
resource "aws_vpc" "principal" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "${var.projet}-vpc" }
}

# 2. La passerelle Internet : la porte entre le VPC et Internet
resource "aws_internet_gateway" "sortie" {
  vpc_id = aws_vpc.principal.id
  tags   = { Name = "${var.projet}-igw" }
}

# 3. Le sous-réseau public : la partie du VPC où vivra la VM
# Risque accepte (Trivy AWS-0164 et Semgrep) : un site web public a besoin d une adresse publique
# nosemgrep: terraform.aws.security.aws-subnet-has-public-ip-address.aws-subnet-has-public-ip-address
resource "aws_subnet" "public" {
  vpc_id            = aws_vpc.principal.id
  cidr_block        = "10.0.1.0/24"
  availability_zone = "${var.region}a"
  #trivy:ignore:AWS-0164 risque accepte : un site web public a besoin d une adresse publique
  map_public_ip_on_launch = true # la VM reçoit une adresse publique
  tags                    = { Name = "${var.projet}-public" }
}

# 4. La table de routage : « tout ce qui sort va vers la passerelle »
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.principal.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.sortie.id
  }

  tags = { Name = "${var.projet}-routes" }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

# 5. Le pare-feu (security group) de la VM
# Les descriptions restent sans accents : AWS les refuse dans ce champ.
resource "aws_security_group" "web" {
  name        = "${var.projet}-web"
  description = "CertiChain : HTTP pour tous, SSH pour la formatrice seulement"
  vpc_id      = aws_vpc.principal.id

  ingress {
    description = "HTTP : la page CertiChain"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "SSH : administration depuis mon adresse seulement"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.mon_ip]
  }

  egress {
    description = "Sortie : installer Docker et telecharger l image CertiChain"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    #trivy:ignore:AWS-0104 risque accepte : la VM telecharge Docker et l image au demarrage
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.projet}-web" }
}