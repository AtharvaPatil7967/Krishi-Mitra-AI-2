# Create empty task areas. Active artifacts and the existing caches stay in place.
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'use-d-work.ps1')
foreach ($relative in @('DockerStorage','datasets','datasets\raw','datasets\processed','datasets\field_validation',
        'datasets\manifests','models','models\vision','models\forecasting','models\embeddings','models\llm',
        'experiments','experiments\vision','experiments\forecasting','experiments\rag','experiments\agentic_ai',
        'checkpoints','backups','logs','reports')) {
    $location=Join-Path $workD $relative
    if (!(Test-Path -LiteralPath $location)) {
        [IO.Directory]::CreateDirectory($location) | Out-Null
    }
    $entry=Get-Item -LiteralPath $location -Force
    if (!$entry.PSIsContainer -or ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Unsafe path in workspace'
    }
}

