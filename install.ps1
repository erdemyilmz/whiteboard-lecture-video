# Install this skill for every AI coding agent found on this Windows PC (Agent Skills / SKILL.md standard).
# Usage (PowerShell):  powershell -ExecutionPolicy Bypass -File install.ps1
# Copies the skill to %USERPROFILE%\.agents\skills (shared, vendor-neutral) and into each agent's own folder.
$ErrorActionPreference = "Stop"
$Name = "whiteboard-lecture-video"
$Src = Split-Path -Parent $MyInvocation.MyCommand.Path
$Home_ = $env:USERPROFILE
$Main = Join-Path $Home_ ".agents\skills"
New-Item -ItemType Directory -Force -Path $Main | Out-Null
$Dest = Join-Path $Main $Name
if ($Src -ne $Dest) {
  if (Test-Path $Dest) { Remove-Item -Recurse -Force $Dest }
  Copy-Item -Recurse $Src $Dest
}
Write-Host "installed: $Dest"
# Codex, Gemini CLI and Copilot read .agents\skills already; Claude Code and Cursor get their own copy
foreach ($t in @(".claude", ".cursor")) {
  $parent = Join-Path $Home_ $t
  if (Test-Path $parent) {
    $skills = Join-Path $parent "skills"
    New-Item -ItemType Directory -Force -Path $skills | Out-Null
    $target = Join-Path $skills $Name
    if (Test-Path $target) { Remove-Item -Recurse -Force $target }
    Copy-Item -Recurse $Dest $target
    Write-Host "copied:    $target"
  }
}
Write-Host "Done. Restart your agent (or open a new session) so it picks up the skill."
