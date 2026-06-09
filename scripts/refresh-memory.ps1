# scripts/refresh-memory.ps1
# AstraShield Memory Refresh Script
# Purpose: Reload key architectural and configuration files to reduce context pressure
# and reinforce core project knowledge (design, config, timeline contract).
# Run this proactively when context usage >= 80% (via /context monitoring).
# Always execute from within the project root using relative paths only.

Write-Host "=== AstraShield Project Memory Refresh ===" -ForegroundColor Cyan
Write-Host "Reloading key files to maintain efficient context and project alignment..." -ForegroundColor Yellow
Write-Host ""

# Reload architectural design (the single source of truth)
Write-Host "--- Reloading docs/architectural-design.md (full design contract) ---" -ForegroundColor Green
if (Test-Path "docs/architectural-design.md") {
    $design = Get-Content "docs/architectural-design.md" -Raw
    Write-Host "Loaded $($design.Length) characters from architectural-design.md" -ForegroundColor Gray
    # Output a summary header to reinforce without flooding (full content available via read)
    $header = $design -split "`n" | Select-Object -First 50 | Out-String
    Write-Host $header -ForegroundColor DarkGray
} else {
    Write-Warning "docs/architectural-design.md not found!"
}

Write-Host ""

# Reload config.py (locked constants - single source of truth)
Write-Host "--- Reloading config.py (global locked configuration) ---" -ForegroundColor Green
if (Test-Path "config.py") {
    $config = Get-Content "config.py" -Raw
    Write-Host "Loaded $($config.Length) characters from config.py" -ForegroundColor Gray
    Write-Host $config -ForegroundColor DarkGray
} else {
    Write-Warning "config.py not found!"
}

Write-Host ""

# Reload timeline.json (the golden data contract)
Write-Host "--- Reloading data/golden/timeline.json (frozen interface for all phases) ---" -ForegroundColor Green
if (Test-Path "data/golden/timeline.json") {
    $timeline = Get-Content "data/golden/timeline.json" -Raw
    Write-Host "Loaded $($timeline.Length) characters from timeline.json" -ForegroundColor Gray
    # Pretty print key structure
    try {
        $json = $timeline | ConvertFrom-Json
        Write-Host "Meta: $($json.meta | ConvertTo-Json -Compress)" -ForegroundColor DarkGray
        Write-Host "Catalog count: $($json.catalog.Count)" -ForegroundColor DarkGray
        Write-Host "Events count: $($json.events.Count)" -ForegroundColor DarkGray
        Write-Host "Recommendations count: $($json.recommendations.Count)" -ForegroundColor DarkGray
    } catch {
        Write-Host $timeline -ForegroundColor DarkGray
    }
} else {
    Write-Warning "data/golden/timeline.json not found!"
}

Write-Host ""

# Optional: reload requirements and other core files for completeness
Write-Host "--- Reloading requirements.txt (pinned tech stack) ---" -ForegroundColor Green
if (Test-Path "requirements.txt") {
    $reqs = Get-Content "requirements.txt" -Raw
    Write-Host "Loaded $($reqs.Length) characters from requirements.txt" -ForegroundColor Gray
    Write-Host $reqs -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "=== Memory Refresh Complete ===" -ForegroundColor Cyan
Write-Host "Key files (architectural-design.md, config.py, timeline.json, etc.) reloaded." -ForegroundColor Green
Write-Host "Context pressure should be reduced. Resume normal workflow:" -ForegroundColor Yellow
Write-Host "  - Testers review (line-by-line)" -ForegroundColor Yellow
Write-Host "  - Graphify update (if significant changes)" -ForegroundColor Yellow
Write-Host "  - GitPusher: commit + push (after approval)" -ForegroundColor Yellow
Write-Host ""
Write-Host "All operations remain strictly inside the project directory using relative paths only." -ForegroundColor Magenta
