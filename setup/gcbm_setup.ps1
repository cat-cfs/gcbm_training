$env:SSL_CERT_FILE=""
$env:SSL_CLIENT_CERT=""

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Please install git as it is required by this script"
    exit
}

# Install uv if not present
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv..."
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    $env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","User") + ";" + $env:PATH
}

if (-Not (Test-Path ".\gcbm_training")) {
    git clone https://github.com/cat-cfs/gcbm_training
    Set-Location ./gcbm_training
} elseif (Test-Path ".\gcbm_training\.git") {
    Set-Location ./gcbm_training
    git pull
} elseif (Test-Path ".\.git") {
    git pull
} else {
    Write-Host "Try moving this script to an empty directory and run again"
    exit
}

uv --native-tls python install 3.10
uv python pin 3.10
uv add --native-tls --refresh `
    "numpy<2" `
    jupyter `
    matplotlib `
    setup/GDAL-3.4.3-cp310-cp310-win_amd64.whl `
    git+https://github.com/cat-cfs/spatial_inventory_rollback `
    git+https://github.com/cat-cfs/cbm_defaults `
    git+https://github.com/moja-global/GCBM.InputLoader `
    git+https://github.com/moja-global/GCBM.Data `
    git+https://github.com/cat-cfs/gcbmwalltowall `
    rasterio `
    geopandas `
    earthpy
