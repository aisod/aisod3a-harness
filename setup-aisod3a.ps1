# ============================================================================
# AISOD 3A Harness setup (Windows)
# ============================================================================
# Thin AISOD-branded wrapper around the upstream Hermes Agent installer
# (setup-hermes.ps1). All the real work stays upstream so merges stay easy;
# this script only adds the AISOD 3A identity and next-step hints.
# Usage:  .\setup-aisod3a.ps1 [-RuntimeOnly] [-TestExtras <extras>]
# ============================================================================
param([switch]$RuntimeOnly, [string]$TestExtras = '')
$ErrorActionPreference = 'Stop'

Write-Host ''
Write-Host 'AISOD 3A Harness Setup' -ForegroundColor Blue
Write-Host 'Built on Hermes Agent by Nous Research (MIT) - https://3a.aisod.tech' -ForegroundColor DarkGray
Write-Host ''

$forward = @{}
if ($RuntimeOnly) { $forward['RuntimeOnly'] = $true }
if ($TestExtras) { $forward['TestExtras'] = $TestExtras }
& (Join-Path $PSScriptRoot 'setup-hermes.ps1') @forward
if (-not $?) { exit 1 }

Write-Host ''
Write-Host 'AISOD 3A is ready. The primary command is `aisod3a`; `hermes` keeps working as an alias.' -ForegroundColor Blue
Write-Host '  aisod3a setup     # configure a model provider'
Write-Host '  aisod3a           # start chatting'
Write-Host '  aisod3a --tui     # the full-screen TUI'
Write-Host 'Docs: https://3a.aisod.tech (docs: https://hermes-agent.nousresearch.com/docs)'
Write-Host ''
