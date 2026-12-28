param(
    [string]$ContainerName = "aurevion-dev-postgres",
    [string]$DbUser = "aurevion_dev",
    [string]$DbName = "aurevion_dev",
    [string]$BackupDir = "D:\Development\Backups\Aurevion"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -Path $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
}

$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$dumpFile = Join-Path $BackupDir ("{0}-{1}.dump" -f $DbName, $timestamp)
$checksumFile = "$dumpFile.sha256"

docker exec $ContainerName pg_dump -U $DbUser -d $DbName -Fc -Z 6 > $dumpFile
if ($LASTEXITCODE -ne 0) {
    Remove-Item -Path $dumpFile -ErrorAction SilentlyContinue
    throw "pg_dump failed with exit code $LASTEXITCODE"
}

$hash = (Get-FileHash -Path $dumpFile -Algorithm SHA256).Hash.ToLowerInvariant()
$fileName = Split-Path -Path $dumpFile -Leaf
"$hash  $fileName" | Set-Content -Path $checksumFile -Encoding ASCII

Write-Output "BACKUP_OK: $dumpFile"
Write-Output "SHA256: $hash"
