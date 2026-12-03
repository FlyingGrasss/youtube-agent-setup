<#
.SYNOPSIS
Installs the OpenCode orchestrator setup for the youtube workspace.

.DESCRIPTION
Copies agents, directory-based skills and commands into the global OpenCode
config folder (default) or into this repository's .opencode folder. It also
prepares the workspace folders, installs Python requirements, and sets up the
windows-mcp MCP server config. No API keys are written or requested.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Scope Global
#>
[CmdletBinding()]
param(
    [ValidateSet('Global', 'Project')]
    [string]$Scope = 'Global'
)

$ErrorActionPreference = 'Stop'

function Ensure-Directory {
    param([Parameter(Mandatory = $true)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) {
        New-Item -ItemType Directory -Path $Path -Force | Out-Null
    }
}

$setupRoot = $PSScriptRoot
$repoRoot = Split-Path -Parent $setupRoot

if ($Scope -eq 'Global') {
    $target = Join-Path $env:USERPROFILE '.config\opencode'
}
else {
    $target = Join-Path $repoRoot '.opencode'
}

Write-Host "Setup source : $setupRoot"
Write-Host "Repository   : $repoRoot"
Write-Host "Install scope: $Scope -> $target"
Write-Host ''

Ensure-Directory -Path $target
$targetAgents = Join-Path $target 'agents'
$targetSkills = Join-Path $target 'skills'
$targetCommands = Join-Path $target 'commands'
Ensure-Directory -Path $targetAgents
Ensure-Directory -Path $targetSkills
Ensure-Directory -Path $targetCommands

Copy-Item -Path (Join-Path $setupRoot 'agents\*.md') -Destination $targetAgents -Force
Copy-Item -Path (Join-Path $setupRoot 'skills\*') -Destination $targetSkills -Recurse -Force
Copy-Item -Path (Join-Path $setupRoot 'commands\*.md') -Destination $targetCommands -Force
Write-Host "Copied agents, skills and commands to $target"

# --- OpenCode config -------------------------------------------------------
$template = Join-Path $setupRoot 'opencode.template.jsonc'
$config = Join-Path $target 'opencode.jsonc'

if (Test-Path -LiteralPath $config) {
    Write-Host "Existing opencode.jsonc found: left untouched."
    $stagedTemplate = Join-Path $target 'opencode.template.jsonc'
    Copy-Item -LiteralPath $template -Destination $stagedTemplate -Force
    Write-Host "Template staged beside it: $stagedTemplate"
    Write-Warning 'Merge the windows-mcp block from that template into your existing config if you want desktop control.'
}
else {
    $uvx = Get-Command uvx -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($uvx) {
        $uvxPath = $uvx.Source
        if (-not $uvxPath) { $uvxPath = $uvx.Definition }
        Write-Host "Using uvx: $uvxPath"
    }
    else {
        $uvxPath = 'uvx'
        Write-Warning 'uvx was not found on PATH. Install uv (https://docs.astral.sh/uv/) or edit command[0] in the new config.'
    }

    $rendered = [System.IO.File]::ReadAllText($template).Replace('__UVX__', $uvxPath)
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($config, $rendered, $utf8NoBom)
    Write-Host "Wrote OpenCode config: $config"
}

# --- Workspace folders -----------------------------------------------------
$workspaceFolders = @(
    (Join-Path $repoRoot 'elraenn\.harness\models'),
    (Join-Path $repoRoot 'elraenn\original clips\Elraenn'),
    (Join-Path $repoRoot 'elraenn\original clips\RRaenee'),
    (Join-Path $repoRoot 'elraenn\results after editing\final versions')
)
foreach ($folder in $workspaceFolders) {
    Ensure-Directory -Path $folder
}
Write-Host 'Workspace folders are ready.'

$urlsFile = Join-Path $repoRoot 'elraenn\.harness\urls.txt'
if (Test-Path -LiteralPath $urlsFile) {
    Write-Host 'urls.txt already exists: left untouched.'
}
else {
    $urlsSource = Join-Path $repoRoot 'elraenn\.harness\urls.example.txt'
    if (-not (Test-Path -LiteralPath $urlsSource)) {
        $urlsSource = Join-Path $setupRoot 'urls.example.txt'
    }
    if (Test-Path -LiteralPath $urlsSource) {
        Copy-Item -LiteralPath $urlsSource -Destination $urlsFile
        Write-Host 'Created urls.txt from the example list.'
    }
    else {
        Write-Warning 'No urls.example.txt found; urls.txt was not created. Drop a .txt or .docx list onto DOWNLOAD.bat instead.'
    }
}

# --- Python packages -------------------------------------------------------
$nvidia = Get-Command nvidia-smi -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$python = Get-Command python -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $python) {
    Write-Warning 'python was not found on PATH. Install Python 3 from https://www.python.org/downloads/ and rerun this script.'
}
else {
    $requirements = Join-Path $repoRoot 'requirements.txt'
    if (-not (Test-Path -LiteralPath $requirements)) {
        $requirements = Join-Path $setupRoot 'requirements.txt'
    }
    if (Test-Path -LiteralPath $requirements) {
        Write-Host "Installing core Python requirements from $requirements ..."
        & python -m pip install --user -r $requirements
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "pip exited with code $LASTEXITCODE for the core requirements."
        }
    }
    else {
        Write-Warning 'No requirements.txt found; core Python packages were not installed.'
    }

    if ($nvidia) {
        Write-Host 'NVIDIA GPU detected (nvidia-smi found).'
        $answer = Read-Host -Prompt 'Install CUDA PyTorch 2.11 + torchvision + spandrel now? [Y/n]'
        if ([string]::IsNullOrWhiteSpace($answer) -or $answer -match '^[Yy]') {
            Write-Host 'Installing CUDA PyTorch (cu128) ...'
            & python -m pip install --user --index-url https://download.pytorch.org/whl/cu128 torch==2.11.0+cu128 torchvision==0.26.0+cu128
            if ($LASTEXITCODE -ne 0) {
                Write-Warning "CUDA PyTorch install exited with code $LASTEXITCODE."
            }
            Write-Host 'Installing spandrel ...'
            & python -m pip install --user spandrel
            if ($LASTEXITCODE -ne 0) {
                Write-Warning "spandrel install exited with code $LASTEXITCODE."
            }
        }
        else {
            Write-Warning 'Skipped GPU packages. RENDER NEW.bat needs them.'
        }

        $model = Join-Path $repoRoot 'elraenn\.harness\models\RealESRGAN_x4plus.pth'
        $needModel = (-not (Test-Path -LiteralPath $model)) -or ((Get-Item -LiteralPath $model).Length -lt 60000000)
        if ($needModel) {
            Write-Host 'Downloading RealESRGAN_x4plus.pth (about 64 MB) ...'
            try {
                Invoke-WebRequest -Uri 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth' -OutFile $model -UseBasicParsing -TimeoutSec 600
                Write-Host 'Model downloaded.'
            }
            catch {
                Write-Warning "Model download failed: $($_.Exception.Message). Delete any partial file and rerun, or place RealESRGAN_x4plus.pth in $(Split-Path -Parent $model) manually."
            }
        }
        else {
            Write-Host 'RealESRGAN_x4plus.pth already present.'
        }
    }
    else {
        Write-Warning 'No NVIDIA GPU detected (nvidia-smi not found). Skipped CUDA PyTorch, spandrel and the Real-ESRGAN download.'
        Write-Warning 'RENDER NEW.bat needs NVIDIA. DOWNLOAD.bat and SPLIT.bat still work without it.'
    }
}

# --- Final checklist -------------------------------------------------------
Write-Host ''
Write-Host '=== Final checklist ==='
Write-Host "[x] Agents, skills, commands installed to $target"
Write-Host "[x] OpenCode config: $config"
Write-Host "[x] Workspace folders: elraenn\.harness\models, original clips\Elraenn, original clips\RRaenee, results after editing\final versions"
Write-Host '[ ] Open the OpenCode App in this repository and run /mcps; windows-mcp should show as connected.'
Write-Host '[ ] Run /connect in the App and sign in to a model provider (no API keys are stored by this script).'
Write-Host '[ ] Try DOWNLOAD.bat first; drop a URL list onto it if urls.txt is empty.'
if ($python -and -not $nvidia) {
    Write-Host '[!] No NVIDIA GPU: RENDER NEW.bat will not work here. DOWNLOAD.bat and SPLIT.bat still work.'
}
Write-Host ''
Write-Host 'Rerun any time with: powershell -ExecutionPolicy Bypass -File .\agent-setup\install.ps1 -Scope Global'
