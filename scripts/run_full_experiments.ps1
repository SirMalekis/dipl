# Полный воспроизводимый прогон: 7 серий + functional + structural.
# Запуск: .\scripts\run_full_experiments.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

Write-Host "=== 7 основных серий ==="
& powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_experiments.ps1

Write-Host "=== functional-серия (20 seed x 5 x 2) ==="
& python .\scripts\functional_stability.py

Write-Host "=== структурный ансамбль (200 seed x 5) ==="
& python .\scripts\structural_ensemble.py

Write-Host "Готово: основные серии, functional и structural."
