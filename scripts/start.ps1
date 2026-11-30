param([switch]$LoadDemo)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    if (-not (Test-Path -LiteralPath '.env')) {
        $bytes = New-Object byte[] 32
        $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
        try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
        $secret = [BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant()
        $path = Join-Path (Get-Location).Path '.env'
        $file = [IO.File]::Open($path, [IO.FileMode]::CreateNew)
        $writer = [IO.StreamWriter]::new($file, [Text.UTF8Encoding]::new($false))
        try { $writer.WriteLine("POSTGRES_PASSWORD=$secret") }
        finally { $writer.Dispose() }
    }
    docker compose up -d --build --wait --wait-timeout 180
    if ($LASTEXITCODE -ne 0) { throw 'Le démarrage Docker Compose a échoué.' }
    if ($LoadDemo) {
        docker compose exec -T api python -m littrust.cli load-demo data/samples/demo-catalog.csv
        if ($LASTEXITCODE -ne 0) { throw 'Le chargement du catalogue a échoué.' }
    }
    docker compose port web 8080
} finally {
    Pop-Location
}
