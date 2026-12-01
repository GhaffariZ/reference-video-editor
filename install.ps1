<#
.SYNOPSIS
Install the reference-video-editor skill for Antigravity, Claude Code, Codex, Gemini CLI, Cursor, Windsurf, or the current project (removing legacy v1 editing-ceremony-teasers if present).
.EXAMPLE
.\install.ps1 -Target all
.\install.ps1 -Target antigravity,claude,codex
#>
param(
    [ValidateSet("all", "antigravity", "claude", "codex", "gemini", "cursor", "windsurf", "project")]
    [string[]]$Target = @("all")
)

$ErrorActionPreference = "Stop"
$skillName = "reference-video-editor"
$legacyName = "editing-ceremony-teasers"
$src = Join-Path $PSScriptRoot "skills\$skillName"
if (-not (Test-Path (Join-Path $src "SKILL.md"))) {
    throw "Skill source not found at $src"
}

$homeDir = $HOME
$destRoots = @{
    "antigravity" = (Join-Path $homeDir ".agents\skills")
    "claude"      = (Join-Path $homeDir ".claude\skills")
    "codex"       = (Join-Path $homeDir ".codex\skills")
    "gemini"      = (Join-Path $homeDir ".gemini\skills")
    "cursor"      = (Join-Path $homeDir ".cursor\skills")
    "windsurf"    = (Join-Path $homeDir ".codeium\windsurf\skills")
    "project"     = (Join-Path (Get-Location) ".agents\skills")
}

$chosen = if ($Target -contains "all") {
    @("antigravity", "claude", "codex", "gemini", "cursor", "windsurf")
} else {
    $Target
}

foreach ($t in $chosen) {
    $root = $destRoots[$t]
    New-Item -ItemType Directory -Force -Path $root | Out-Null
    $legacy = Join-Path $root $legacyName
    if (Test-Path $legacy) {
        Remove-Item -LiteralPath $legacy -Recurse -Force
        Write-Output "Removed legacy [$t] -> $legacy"
    }
    $dest = Join-Path $root $skillName
    if (Test-Path $dest) { Remove-Item -LiteralPath $dest -Recurse -Force }
    Copy-Item -LiteralPath $src -Destination $dest -Recurse -Force
    Write-Output "Installed [$t] -> $dest"
}
