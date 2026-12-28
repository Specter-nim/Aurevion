param(
    [Parameter(Mandatory = $true)]
    [string]$DumpPath
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -Path $DumpPath)) {
    throw "Backup file not found: $DumpPath"
}

$checksumFile = "$DumpPath.sha256"
if (-not (Test-Path -Path $checksumFile)) {
    throw "Checksum file not found: $checksumFile"
}

$expectedLine = (Get-Content -Path $checksumFile -TotalCount 1).Trim()
$expectedHash = ($expectedLine -split '\s+')[0].ToLowerInvariant()
$actualHash = (Get-FileHash -Path $DumpPath -Algorithm SHA256).Hash.ToLowerInvariant()

if ($actualHash -ne $expectedHash) {
    throw "SHA256 mismatch for $DumpPath. Expected $expectedHash, got $actualHash"
}

Write-Output "VERIFY_OK: $DumpPath"
Write-Output "SHA256: $actualHash"
