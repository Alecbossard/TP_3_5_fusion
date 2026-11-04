# Lance sra5 avec la grammaire du TP Fusion Multimodale.
# Placer ce script et grammaire_fusion.grxml a la racine de TP_3_5_fusion.
$ErrorActionPreference = 'Stop'
$racine = $PSScriptRoot
$repertoireOutils = Join-Path $racine 'outils\sra5'
$grammaireSource = Join-Path $racine 'grammaire_fusion.grxml'

if (-not (Test-Path -LiteralPath $repertoireOutils)) {
    throw "Le dossier sra5 est introuvable : $repertoireOutils"
}
if (-not (Test-Path -LiteralPath $grammaireSource)) {
    throw "Le fichier de grammaire est introuvable : $grammaireSource"
}

$programme = Get-ChildItem -LiteralPath $repertoireOutils -Recurse -File -Filter 'sra5.exe' |
    Select-Object -First 1
if (-not $programme) {
    throw "Aucun sra5.exe trouve sous $repertoireOutils. Verifier que l'archive sra5 a ete extraite."
}

$grammaireDestination = Join-Path $programme.DirectoryName 'grammaire_fusion.grxml'
Copy-Item -LiteralPath $grammaireSource -Destination $grammaireDestination -Force
Write-Host "Executable : $($programme.FullName)"
Write-Host "Grammaire : $grammaireDestination"
Write-Host 'Bus Ivy : 127.255.255.255:2010'

Push-Location -LiteralPath $programme.DirectoryName
try {
    & $programme.FullName -b '127.255.255.255:2010' -p 'off' -g 'grammaire_fusion.grxml'
}
finally {
    Pop-Location
}
