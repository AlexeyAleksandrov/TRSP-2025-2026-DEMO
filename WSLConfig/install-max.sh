#!/bin/bash
# Скрипт установки Max мессенджера в WSL с поддержкой GUI

set -e

echo "=== Установка Max мессенджера в WSL ==="
echo ""

# Проверка WSLg
if [ -z "$DISPLAY" ] && [ -z "$WAYLAND_DISPLAY" ]; then
    echo "⚠️  WSLg не обнаружен. Убедитесь, что вы используете WSL2 с поддержкой GUI."
    echo "   Для Windows 11 или Windows 10 (22H2+) WSLg включен по умолчанию."
    exit 1
fi

echo "✓ WSLg обнаружен"

# Обновление системы
echo ""
echo "Обновление списка пакетов..."
sudo apt update

# Установка необходимых пакетов
echo ""
echo "Установка зависимостей..."
sudo apt install -y flatpak libnotify-bin dbus-x11

# Настройка XDG_RUNTIME_DIR для D-Bus и Flatpak
echo ""
echo "Настройка окружения для D-Bus..."

# Создание безопасной директории для runtime
USER_RUNTIME_DIR="/tmp/runtime-$(id -u)"
if [ ! -d "$USER_RUNTIME_DIR" ]; then
    mkdir -p "$USER_RUNTIME_DIR"
    chmod 700 "$USER_RUNTIME_DIR"
fi

export XDG_RUNTIME_DIR="$USER_RUNTIME_DIR"
echo "✓ XDG_RUNTIME_DIR установлен: $XDG_RUNTIME_DIR"

# Инициализация D-Bus сессии для Flatpak
echo "Инициализация D-Bus сессии..."
if [ -z "$DBUS_SESSION_BUS_ADDRESS" ]; then
    eval $(dbus-launch --sh-syntax)
    export DBUS_SESSION_BUS_ADDRESS
    echo "✓ D-Bus сессия запущена"
else
    echo "✓ D-Bus сессия уже активна"
fi

# Создание директорий Flatpak если не существуют
mkdir -p ~/.local/share/flatpak

# Добавление Flathub репозитория (пользовательский режим)
echo ""
echo "Добавление Flathub репозитория..."
flatpak remote-add --user --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo

# Установка Max мессенджера (пользовательский режим)
echo ""
echo "Установка Max мессенджера..."
flatpak install --user -y flathub ru.max.MAX

# Создание директории для скриптов
mkdir -p ~/.local/bin

# Создание скрипта запуска
cat > ~/.local/bin/start-max.sh << 'EOF'
#!/bin/bash
# Запуск Max с поддержкой уведомлений

# Экспорт переменных окружения для GUI
export DISPLAY=${DISPLAY:-:0}
export WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-wayland-0}

# Запуск D-Bus если не запущен
if [ -z "$DBUS_SESSION_BUS_ADDRESS" ]; then
    eval $(dbus-launch --sh-syntax)
fi

# Запуск Max
echo "Запуск Max мессенджера..."
flatpak run --user ru.max.MAX "$@"
EOF

chmod +x ~/.local/bin/start-max.sh

# Добавление ~/.local/bin в PATH если его там нет
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    echo "✓ Добавлен ~/.local/bin в PATH"
fi

echo ""
echo "=== Установка завершена успешно! ==="
echo ""
echo "Для запуска Max используйте команду:"
echo "  start-max.sh"
echo ""
echo "Или напрямую:"
echo "  flatpak run ru.max.MAX"
echo ""
echo "Для настройки автозапуска при загрузке Windows,"
echo "используйте скрипт start-max-windows.vbs"
