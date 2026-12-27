# outputs.tf : les informations utiles affichées après terraform apply

output "id_instance" {
  description = "Identifiant de la VM"
  value       = aws_instance.web.id
}

output "ip_publique" {
  description = "Adresse publique de la VM"
  value       = aws_instance.web.public_ip
}

output "url_certichain" {
  description = "Adresse de CertiChain dans le navigateur"
  value       = "http://${aws_instance.web.public_ip}"
}

output "role_vm" {
  description = "Rôle IAM porté par la VM"
  value       = aws_iam_role.vm.name
}

output "bucket_pdf" {
  description = "Nom du bucket des PDF (créé en partie 5)"
  value       = local.bucket_pdf
}