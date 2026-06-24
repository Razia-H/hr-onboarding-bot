# deploy_azure.ps1
# -----------------
# Full Azure deployment - NO Docker required.
# ACR builds the image in the cloud using az acr build.
#
# Run from the project root in PowerShell:
#   .\deploy_azure.ps1

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# ── CONFIG — edit these ──────────────────────────────────────────────────────
$RESOURCE_GROUP = "hr-onboarding-rg"
$LOCATION       = "eastus"
$ACR_NAME       = "hronboardingrazia2025"    # must be globally unique, lowercase, no hyphens
$APP_NAME       = "hr-onboarding-bot"
$ENVIRONMENT    = "hr-onboarding-env"
$IMAGE_TAG      = "latest"
# ─────────────────────────────────────────────────────────────────────────────

Write-Host ""
Write-Host "Step 1: Log in to Azure" -ForegroundColor Cyan
az login

Write-Host ""
Write-Host "Step 2: Create Resource Group" -ForegroundColor Cyan
az group create `
  --name $RESOURCE_GROUP `
  --location $LOCATION

Write-Host ""
Write-Host "Step 3: Create Azure Container Registry" -ForegroundColor Cyan
az acr create `
  --resource-group $RESOURCE_GROUP `
  --name $ACR_NAME `
  --sku Basic `
  --admin-enabled true

Write-Host ""
Write-Host "Step 4: Build image in the cloud (no Docker needed)" -ForegroundColor Cyan
az acr build `
  --registry $ACR_NAME `
  --image "${APP_NAME}:${IMAGE_TAG}" `
  .

Write-Host ""
Write-Host "Step 5: Create Container Apps Environment" -ForegroundColor Cyan
az containerapp env create `
  --name $ENVIRONMENT `
  --resource-group $RESOURCE_GROUP `
  --location $LOCATION

Write-Host ""
Write-Host "Step 6: Deploy Container App" -ForegroundColor Cyan
$SecureKey = Read-Host -Prompt "   Enter your GROQ_API_KEY" -AsSecureString
$GROQ_PLAIN = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
                [Runtime.InteropServices.Marshal]::SecureStringToBSTR($SecureKey))

$ACR_USERNAME = az acr credential show --name $ACR_NAME --query username -o tsv
$ACR_PASSWORD = az acr credential show --name $ACR_NAME --query "passwords[0].value" -o tsv

az containerapp create `
  --name $APP_NAME `
  --resource-group $RESOURCE_GROUP `
  --environment $ENVIRONMENT `
  --image "${ACR_NAME}.azurecr.io/${APP_NAME}:${IMAGE_TAG}" `
  --registry-server "${ACR_NAME}.azurecr.io" `
  --registry-username $ACR_USERNAME `
  --registry-password $ACR_PASSWORD `
  --target-port 8000 `
  --ingress external `
  --min-replicas 1 `
  --max-replicas 3 `
  --cpu 0.5 `
  --memory 1Gi `
  --secrets "groq-api-key=$GROQ_PLAIN" `
  --env-vars "GROQ_API_KEY=secretref:groq-api-key" "PYTHONUNBUFFERED=1"

Write-Host ""
Write-Host "Deployment complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Your app URL:" -ForegroundColor Cyan
$FQDN = az containerapp show `
  --name $APP_NAME `
  --resource-group $RESOURCE_GROUP `
  --query properties.configuration.ingress.fqdn `
  --output tsv
Write-Host "   https://$FQDN" -ForegroundColor Yellow

Write-Host ""
Write-Host "To view live logs run:" -ForegroundColor Cyan
Write-Host "   az containerapp logs show --name $APP_NAME --resource-group $RESOURCE_GROUP --follow" -ForegroundColor Gray