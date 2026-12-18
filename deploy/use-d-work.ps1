# Process scope only. Dot-source from a local PowerShell session before build and test jobs.
$workD='D:\Refine_Krishi_mitra_ai\Krishi_Mitra_Work'
if (!(Test-Path -LiteralPath $workD -PathType Container) -or (Get-Item -LiteralPath $workD).LinkType) {
    throw 'Expected dedicated D work directory'
}
# Resolve each component first. Refuse redirects outside the work tree.
foreach ($relative in @('Temp','PipCache','NpmCache','NpmCache\logs','Torch','HuggingFace','HuggingFace\hub',
        'HuggingFace\datasets','Cache','Cache\Matplotlib','Cache\uv','Cache\numba','Cache\triton',
        'Cache\torchinductor','Cache\pytools','Cache\sklearn')) {
    $folder = Join-Path $workD $relative
    if (!(Test-Path -LiteralPath $folder)) {
        [System.IO.Directory]::CreateDirectory($folder) | Out-Null
    }
    $item=Get-Item -LiteralPath $folder -Force -ErrorAction Stop
    if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Unexpected workspace redirect'
    }
}
$env:KM_WORKSPACE=$workD
$env:TEMP="$workD\Temp"
$env:TMP=$env:TEMP
$env:TMPDIR=$env:TEMP
$env:PIP_CACHE_DIR="$workD\PipCache"
$env:npm_config_cache="$workD\NpmCache"
$env:TORCH_HOME="$workD\Torch"
$env:HF_HOME="$workD\HuggingFace"
$env:XDG_CACHE_HOME="$workD\Cache"
$env:PYTHONUTF8='1'
$env:MPLCONFIGDIR="$workD\Cache\Matplotlib"
$env:UV_CACHE_DIR="$workD\Cache\uv"
$env:npm_config_logs_dir="$workD\NpmCache\logs"
$env:JOBLIB_TEMP_FOLDER=$env:TEMP
$env:HF_HUB_CACHE="$workD\HuggingFace\hub"
$env:HF_DATASETS_CACHE="$workD\HuggingFace\datasets"
$env:NUMBA_CACHE_DIR="$workD\Cache\numba"
$env:TRITON_CACHE_DIR="$workD\Cache\triton"
$env:TORCHINDUCTOR_CACHE_DIR="$workD\Cache\torchinductor"
$env:SCIKIT_LEARN_DATA="$workD\Cache\sklearn"
$env:PIP_DISABLE_PIP_VERSION_CHECK='1'
$env:npm_config_update_notifier='false'

