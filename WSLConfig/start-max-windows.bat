@echo off
REM Альтернативный BAT скрипт для запуска Max в WSL
REM Можно использовать вместо VBS скрипта

REM Измените "Ubuntu" на название вашего WSL дистрибутива если используется другой
start /B wsl.exe -d Ubuntu -- bash -c "export DISPLAY=:0; export WAYLAND_DISPLAY=wayland-0; ~/.local/bin/start-max.sh"
