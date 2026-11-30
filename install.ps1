<#
.SYNOPSIS
Install the editing-ceremony-teasers skill for Antigravity, Claude Code, Codex, Gemini CLI, Cursor, Windsurf, or the current project.
.EXAMPLE
.\install.ps1 -Target all
.\install.ps1 -Target antigravity,claude,codex
#>
param(
    [ValidateSet("all", "antigravity", "claude", "codex", "gemini", "cursor", "windsurf", "project")]
    [string[]]$Target = @("all")
)

$ErrorActionPreference = "Stop"
$src = Join-Path $PSScriptRoot "skills\editing-ceremony-teasers"
if (-not (Test-Path (Join-Path $src "SKILL.md"))) {
    throw "Skill source not found at $src"
}

$homeDir = $HOME
$destMap = @{
    "antigravity" = (Join-Path $homeDir ".agents\skills\editing-ceremony-teasers")
    "claude"      = (Join-Path $homeDir ".claude\skills\editing-ceremony-teasers")
    "codex"       = (Join-Path $homeDir ".codex\skills\editing-ceremony-teasers")
    "gemini"      = (Join-Path $homeDir ".gemini\skills\editing-ceremony-teasers")
    "cursor"      = (Join-Path $homeDir ".cursor\skills\editing-ceremony-teasers")
    "windsurf"    = (Join-Path $homeDir ".codeium\windsurf\skills\editing-ceremony-teasers")
    "project"     = (Join-Path (Get-Location) ".agents\skills\editing-ceremony-teasers")
}

$chosen = if ($Target -contains "all") {
    @("antigravity", "claude", "codex", "gemini", "cursor", "windsurf")
} else {
    $Target
}

foreach ($t in $chosen) {
    $dest = $destMap[$t]
    New-Item -ItemType Directory -Force -Path (Split-Path $dest -Parent) | Out-Null
    if (Test-Path $dest) { Remove-Item -LiteralPath $dest -Recurse -Force }
    Copy-Item -LiteralPath $src -Destination $dest -Recurse -Force
    Write-Output "Installed [$t] -> $dest"
}
