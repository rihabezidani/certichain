# secrets-vers-ssm.ps1 : copie les 4 secrets du fichier .env vers SSM Parameter Store
# Type SecureString : la valeur est chiffrée dans AWS.
# Le script n'affiche JAMAIS les valeurs, seulement les noms.
# A relancer après chaque redémarrage de LocalStack (il repart vide).

$noms    = "SECRET_KEY", "ADMIN_PASSWORD", "ECOLE_CLE_PRIVEE", "CONTRAT_ADRESSE"
$fichier = Join-Path $PSScriptRoot "..\.env"
$copies  = 0

foreach ($ligne in Get-Content $fichier) {
    if ($ligne -match '^\s*([A-Z_]+)\s*=\s*(.*)$' -and $noms -contains $Matches[1]) {
        $nom    = $Matches[1]
        $valeur = $Matches[2].Trim().Trim('"').Trim("'")

        aws ssm put-parameter --name "/certichain/$nom" --type SecureString --value $valeur --overwrite --output text | Out-Null

        if ($LASTEXITCODE -eq 0) { Write-Host "OK      /certichain/$nom"; $copies++ }
        else                     { Write-Host "ERREUR  /certichain/$nom" }
    }
}

Write-Host "$copies/4 secrets copies dans SSM"