# Generate a pronunciation mp3 with edge-tts (via uvx).
# Usage: powershell -File gen_audio.ps1 -Text "resilient" -OutDir <dir> [-Voice en-US-AriaNeural]
# Prints the full path of the generated mp3 on success.
param(
    [Parameter(Mandatory = $true)][string]$Text,
    [Parameter(Mandatory = $true)][string]$OutDir,
    [string]$Voice = "en-US-AriaNeural"
)
$ErrorActionPreference = "Stop"

# uv was installed with winget; a fresh shell may not have it on PATH yet.
if (-not (Get-Command uvx -ErrorAction SilentlyContinue)) {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "User") + ";" + [Environment]::GetEnvironmentVariable("Path", "Machine")
}
if (-not (Get-Command uvx -ErrorAction SilentlyContinue)) {
    throw "uvx not found. Install with: winget install --id astral-sh.uv -e --scope user"
}

# File name: lowercase, spaces -> underscore, drop anything else unsafe.
$name = $Text.Trim().ToLower() -replace "\s+", "_" -replace "[^a-z0-9_\-']", ""
$name = $name -replace "'", ""
if (-not $name) { throw "Could not derive a file name from '$Text'" }

New-Item -ItemType Directory -Force $OutDir | Out-Null
$out = Join-Path $OutDir "$name.mp3"
uvx edge-tts --voice $Voice --text $Text --write-media $out | Out-Null
if (-not (Test-Path $out) -or (Get-Item $out).Length -eq 0) { throw "edge-tts produced no audio for '$Text'" }
Write-Output $out
