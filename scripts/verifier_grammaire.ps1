# Test SAPI sans microphone : charge la vraie grammaire et emule les phrases.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$racineTP = Split-Path -Parent $PSScriptRoot
$infoTP = [System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() |
    Where-Object { $_.Culture.Name -eq 'fr-FR' } | Select-Object -First 1
if (-not $infoTP) { throw 'Moteur SAPI fr-FR absent' }
$moteurTP = New-Object System.Speech.Recognition.SpeechRecognitionEngine($infoTP)
try {
    $grammaireTP = New-Object System.Speech.Recognition.Grammar((Join-Path $racineTP 'grammaire_fusion.grxml'))
    $moteurTP.LoadGrammar($grammaireTP)
    $phrasesTP = @('créer','dessiner','déplacer','cet objet','cette forme','ici',
                  'de cette couleur','rouge','vert','bleu','valider','validez','confirmer',
                  'confirmer la commande','valider la commande','annuler')
    foreach ($formeTP in @('rectangle','cercle','triangle','losange')) {
        $phrasesTP += "créer un $formeTP"
        $phrasesTP += "créer un $formeTP de cette couleur ici"
        $phrasesTP += "créer un $formeTP ici de cette couleur"
        foreach ($couleurTP in @('rouge','vert','bleu')) {
            $phrasesTP += "créer un $formeTP $couleurTP ici"
            $phrasesTP += "créer un $formeTP ici $couleurTP"
            $phrasesTP += "déplacer ce $formeTP $couleurTP ici"
        }
    }
    foreach ($phraseTP in $phrasesTP) {
        $resultatTP = $moteurTP.EmulateRecognize($phraseTP)
        if ($null -eq $resultatTP -or $resultatTP.Semantics.Value -ne 'commande') {
            throw "Phrase refusee ou valeur semantique manquante : $phraseTP"
        }
    }
    Write-Output ("SAPI fr-FR : " + $phrasesTP.Count + ' phrases et valeur semantique : OK')
    foreach ($phraseTP in @('un rectangle créer cercle rouge ici','créer cercle triangle','valider annuler')) {
        if ($null -ne $moteurTP.EmulateRecognize($phraseTP)) {
            throw "Assemblage incoherent accepte : $phraseTP"
        }
    }
    Write-Output 'Trois assemblages incoherents refuses : OK'
    Write-Output 'Emulation linguistique uniquement : ne valide pas le microphone.'
} finally { $moteurTP.Dispose() }
