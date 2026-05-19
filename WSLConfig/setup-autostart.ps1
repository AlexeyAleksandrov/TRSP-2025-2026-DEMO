# PowerShell скрипт для настройки автозапуска Max при загрузке Windows

param(
    [switch]$Enable,
    [switch]$Disable,
    [switch]$Status
)

$scriptPath = Join-Path $PSScriptRoot "start-max-windows.vbs"
$startupFolder = [System.Environment]::GetFolderPath('Startup')
$shortcutPath = Join-Path $startupFolder "Max-WSL.lnk"

function Enable-Autostart {
    if (-not (Test-Path $scriptPath)) {
        Write-Host "❌ Ошибка: Файл $scriptPath не найден!" -ForegroundColor Red
        exit 1
    }

    $WScriptShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WScriptShell.CreateShortcut($shortcutPath)
    $Shortcut.TargetPath = "wscript.exe"
    $Shortcut.Arguments = "`"$scriptPath`""
    $Shortcut.WorkingDirectory = $PSScriptRoot
    $Shortcut.Description = "Запуск Max мессенджера в WSL"
    $Shortcut.Save()

    Write-Host "✅ Автозапуск Max включен!" -ForegroundColor Green
    Write-Host "   Ярлык создан: $shortcutPath" -ForegroundColor Gray
}

function Disable-Autostart {
    if (Test-Path $shortcutPath) {
        Remove-Item $shortcutPath -Force
        Write-Host "✅ Автозапуск Max отключен!" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Автозапуск уже отключен." -ForegroundColor Yellow
    }
}

function Show-Status {
    if (Test-Path $shortcutPath) {
        Write-Host "✅ Автозапуск включен" -ForegroundColor Green
        Write-Host "   Ярлык: $shortcutPath" -ForegroundColor Gray
    } else {
        Write-Host "❌ Автозапуск отключен" -ForegroundColor Yellow
    }
}

# Главная логика
if ($Enable) {
    Enable-Autostart
} elseif ($Disable) {
    Disable-Autostart
} elseif ($Status) {
    Show-Status
} else {
    Write-Host "=== Настройка автозапуска Max мессенджера ===" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Использование:" -ForegroundColor White
    Write-Host "  .\setup-autostart.ps1 -Enable   # Включить автозапуск" -ForegroundColor Gray
    Write-Host "  .\setup-autostart.ps1 -Disable  # Отключить автозапуск" -ForegroundColor Gray
    Write-Host "  .\setup-autostart.ps1 -Status   # Проверить статус" -ForegroundColor Gray
    Write-Host ""
    
    $choice = Read-Host "Включить автозапуск? (Y/N)"
    if ($choice -eq 'Y' -or $choice -eq 'y') {
        Enable-Autostart
    } else {
        Write-Host "Операция отменена." -ForegroundColor Yellow
    }
}
