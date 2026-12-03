param(
    [Parameter(Mandatory = $true)]
    [string]$File,
    [ValidateSet('pomf2', 'uguu', 'tmpfiles')]
    [string]$Provider = 'pomf2',
    [switch]$WhatIf
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $File -PathType Leaf)) {
    throw "File not found: $File"
}

$full = (Resolve-Path -LiteralPath $File).Path
$size = (Get-Item -LiteralPath $full).Length
if ($size -le 0) {
    throw "File is empty: $full"
}

switch ($Provider) {
    'pomf2' {
        $curlArgs = @('-sS', '--fail', '--max-time', '600', '-F', "files[]=@$full", 'https://pomf2.lain.la/upload.php')
    }
    'uguu' {
        $curlArgs = @('-sS', '--fail', '--max-time', '600', '-F', "files[]=@$full", 'https://uguu.se/upload.php')
    }
    'tmpfiles' {
        $curlArgs = @('-sS', '--fail', '--max-time', '600', '-F', "file=@$full", 'https://tmpfiles.org/api/v1/upload')
    }
}

if ($WhatIf) {
    Write-Output "curl.exe $($curlArgs -join ' ')"
    return
}

$raw = & curl.exe @curlArgs
if ($LASTEXITCODE -ne 0) {
    throw "Upload failed with exit code $LASTEXITCODE. Response: $raw"
}

try {
    $json = $raw | ConvertFrom-Json
}
catch {
    throw "Could not parse host response: $raw"
}

$url = switch ($Provider) {
    'pomf2'    { $json.files[0].url }
    'uguu'     { $json.files[0].url }
    'tmpfiles' { $json.data.url }
}

if (-not $url) {
    throw "No URL in host response: $raw"
}

if ($url.StartsWith('/')) {
    $url = 'https://tmpfiles.org' + $url
}

Write-Output $url
