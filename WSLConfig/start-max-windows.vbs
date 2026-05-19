' VBScript для запуска Max мессенджера в WSL без окна консоли
' Этот скрипт можно добавить в автозагрузку Windows
' Поддерживает как Flatpak, так и DEB установку Max

Set objShell = CreateObject("WScript.Shell")

' Запуск Max в WSL в фоновом режиме (без окна консоли)
' Измените "Ubuntu" на название вашего WSL дистрибутива если используется другой
' Скрипт автоматически определит метод установки (DEB или Flatpak)
objShell.Run "wsl.exe -d Ubuntu -- bash -c 'export DISPLAY=:0; export WAYLAND_DISPLAY=wayland-0; nohup ~/.local/bin/start-max.sh > /dev/null 2>&1 &'", 0, False

Set objShell = Nothing
