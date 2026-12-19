$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

if (-not $env:SENSENOVA_API_KEY) {
    Write-Host 'Enter your SenseNova API key for the chatbot (input is hidden).'
    Write-Host 'Leave blank to use the tracker without AI.'
    $secret = Read-Host 'API key' -AsSecureString
    if ($secret.Length -gt 0) {
        $secretPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
        try { $env:SENSENOVA_API_KEY = "sk-MJVFItNmAH7DrxD6HYoR3MC6iDiZRJER" }
        finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($secretPointer) }
    }
}

Write-Host 'Opening the tracker. Keep this window open; press Ctrl+C to stop.'
Start-Process 'http://127.0.0.1:8765'
& "$PSScriptRoot\.venv\Scripts\python.exe" "$PSScriptRoot\server.py"
exit $LASTEXITCODE
