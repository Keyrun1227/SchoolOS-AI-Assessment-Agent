param([switch]$NonInteractive)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$envPath = Join-Path $root '.env'
$values = @{}
if (Test-Path -LiteralPath $envPath) {
  foreach ($line in Get-Content -LiteralPath $envPath) {
    if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$') {
      $name = $Matches[1]; $value = $Matches[2].Trim()
      if ($value.Length -ge 2 -and (($value.StartsWith('"') -and $value.EndsWith('"')) -or ($value.StartsWith("'") -and $value.EndsWith("'")))) { $value = $value.Substring(1,$value.Length-2) }
      $values[$name] = $value
    }
  }
}
$paper = [string]$values['GEMINI_API_KEY']; if (-not $paper) { $paper = [string]$env:GEMINI_API_KEY }
$scout = [string]$values['SCOUT_GEMINI_API_KEY']; if (-not $scout) { $scout = [string]$env:SCOUT_GEMINI_API_KEY }
$changed = $false
function Read-HiddenKey([string]$Prompt) {
  while ($true) {
    $secure = Read-Host $Prompt -AsSecureString
    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    try { $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr) }
    if ([string]::IsNullOrWhiteSpace($plain)) { return '' }
    return $plain.Trim()
  }
}
Write-Host ''
Write-Host 'SchoolOS AI — local Gemini setup' -ForegroundColor Cyan
Write-Host 'Paper generation: GEMINI_API_KEY. Scout: separate SCOUT_GEMINI_API_KEY (no key sharing or fallback).'
if (-not $paper) {
  if ($NonInteractive -or $env:SCHOOLOS_SKIP_GEMINI -eq '1') { Write-Host 'NOT CONFIGURED: GEMINI_API_KEY (AI paper generation unavailable until configured).' -ForegroundColor Yellow }
  else { $paper = Read-HiddenKey 'Gemini API key for question-paper generation (hidden; Enter skips)'; if ($paper) { $values['GEMINI_API_KEY'] = $paper; $changed = $true } else { Write-Host 'Skipped paper-generation key.' -ForegroundColor Yellow } }
} else { Write-Host 'Paper-generation key: configured (connectivity not tested).' -ForegroundColor Green }
if (-not $scout) {
  if ($NonInteractive -or $env:SCHOOLOS_SKIP_GEMINI -eq '1') { Write-Host 'NOT CONFIGURED: SCOUT_GEMINI_API_KEY (Scout Gemini answers unavailable; guided navigation remains available).' -ForegroundColor Yellow }
  else { $scout = Read-HiddenKey 'Separate Gemini API key for Scout (hidden; Enter skips)'; if ($scout) { $values['SCOUT_GEMINI_API_KEY'] = $scout; $changed = $true } else { Write-Host 'Skipped Scout key.' -ForegroundColor Yellow } }
} else { Write-Host 'Scout key: configured (connectivity not tested).' -ForegroundColor Green }
if ($changed) {
  $existingLines = @(); if (Test-Path -LiteralPath $envPath) { $existingLines = @(Get-Content -LiteralPath $envPath) }
  $names = @('GEMINI_API_KEY','SCOUT_GEMINI_API_KEY')
  $newLines = New-Object System.Collections.Generic.List[string]
  foreach ($line in $existingLines) {
    if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=') { if ($names -contains $Matches[1]) { continue } }
    $newLines.Add($line)
  }
  foreach ($name in $names) {
    if ($values.ContainsKey($name) -and $values[$name]) {
      # Existing non-empty values were never prompted for and therefore are not replaced.
      $escaped = ([string]$values[$name]).Replace('"','\"')
      $newLines.Add("$name=`"$escaped`"")
    }
  }
  [IO.File]::WriteAllLines($envPath,$newLines,[Text.UTF8Encoding]::new($false))
  Write-Host 'Saved newly supplied keys to project-root .env (persistent local-only file).' -ForegroundColor Green
  Write-Host 'The .env file is excluded by .gitignore and is not included in release ZIPs.'
}
Write-Host ''
if ($paper) { Write-Host 'Paper generation: key configured; provider connectivity not tested.' -ForegroundColor Green } else { Write-Host 'Paper generation: unavailable without GEMINI_API_KEY; local/template fallback may be available.' -ForegroundColor Yellow }
if ($scout) { Write-Host 'Scout: separate key configured; provider connectivity not tested.' -ForegroundColor Green } else { Write-Host 'Scout: Gemini answers unavailable; deterministic guided navigation remains available.' -ForegroundColor Yellow }
Write-Host 'Non-interactive mode: SCHOOLOS_SKIP_GEMINI=1 or run this script with -NonInteractive.'
