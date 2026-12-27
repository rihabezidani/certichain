# logs.tf : surveiller CertiChain avec CloudWatch

# 1. Le journal de l'application (son nom vient de locals : /certichain/app)
# Risque accepte (Semgrep) : chiffre par la cle geree par AWS, sans cle KMS payante pour le TP
# nosemgrep: terraform.aws.security.aws-cloudwatch-log-group-unencrypted.aws-cloudwatch-log-group-unencrypted
resource "aws_cloudwatch_log_group" "app" {
  name              = local.groupe_logs
  retention_in_days = 30 # au-delà, les lignes sont effacées : ni trop court, ni coûteux
}

# 2. Le filtre : chaque ligne contenant « falsifiee » ajoute 1 au compteur
#    (sans accent : les accents passent mal dans le terminal Windows)
resource "aws_cloudwatch_log_metric_filter" "falsifiees" {
  name           = "attestations-falsifiees"
  log_group_name = aws_cloudwatch_log_group.app.name
  pattern        = "falsifiee"

  metric_transformation {
    name          = "AttestationsFalsifiees"
    namespace     = "CertiChain"
    value         = "1"
    default_value = "0"
  }
}

# 3. L'alarme : 3 attestations falsifiées ou plus en 5 minutes = quelqu'un teste des faux
resource "aws_cloudwatch_metric_alarm" "falsifiees" {
  alarm_name          = "certichain-attestations-falsifiees"
  alarm_description   = "Au moins 3 verifications d attestations falsifiees en 5 minutes"
  namespace           = "CertiChain"
  metric_name         = "AttestationsFalsifiees"
  statistic           = "Sum"
  period              = 300 # 5 minutes
  evaluation_periods  = 1
  threshold           = 3
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching" # aucune ligne = tout va bien
}