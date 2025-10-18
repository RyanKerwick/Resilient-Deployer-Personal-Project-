# scripts/register_release.ps1
# Registers a release with the Resilient Deployer server

param (
    [string]$ServerUrl = "http://127.0.0.1:8000",
    [string]$Service = "hello-service",
    [string]$ArtifactPath = "demo/hello-service"
)

# --- Read version file ---
$VersionFile = Join-Path $ArtifactPath "VERSION"
if (!(Test-Path $VersionFile)) {
    Write-Error "VERSION file not found at $VersionFile"
    exit 1
}
$Version = (Get-Content $VersionFile | Select-Object -First 1).Trim()

# --- Construct JSON ---
$Payload = @{
    service       = $Service
    version       = $Version
    artifact_path = $ArtifactPath
} | ConvertTo-Json -Compress

# --- Show what’s being sent ---
Write-Host "`n=== Sending payload to $ServerUrl/releases ==="
Write-Host $Payload
Write-Host "============================================`n"

# --- Send the request ---
$response = curl.exe -s -X POST "$ServerUrl/releases" `
    -H "Content-Type: application/json" `
    --data-raw $Payload

# --- Show server response ---
Write-Host "Server response:"
Write-Host $response
