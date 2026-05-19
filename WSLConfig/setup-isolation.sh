#!/bin/bash
# Скрипт настройки изоляции Max с firejail и блокировкой при VPN

set -e

echo "========================================="
echo "Настройка изоляции Max Messenger"
echo "========================================="
echo ""

# Установка firejail
echo "[1/4] Установка firejail..."
sudo apt-get update
sudo apt-get install -y firejail

# Копирование профиля firejail
echo "[2/4] Настройка профиля изоляции..."
sudo mkdir -p /etc/firejail
sudo cp max.profile /etc/firejail/max.profile
echo "✓ Профиль установлен: /etc/firejail/max.profile"

# Установка скрипта проверки VPN
echo "[3/5] Установка скрипта проверки VPN..."
chmod +x check-vpn.sh
cp check-vpn.sh ~/.local/bin/check-vpn.sh
echo "✓ Скрипт проверки VPN: ~/.local/bin/check-vpn.sh"

# Установка VPN watchdog
echo "[4/5] Установка VPN watchdog..."
chmod +x vpn-watchdog.sh
cp vpn-watchdog.sh ~/.local/bin/vpn-watchdog.sh
echo "✓ VPN watchdog: ~/.local/bin/vpn-watchdog.sh"

# Обновление start-max.sh
echo "[5/5] Обновление скрипта запуска Max..."
cat > ~/.local/bin/start-max.sh << 'EOF'
#!/bin/bash
# Запуск Max с поддержкой уведомлений и изоляцией

# Экспорт переменных окружения для GUI
export DISPLAY=${DISPLAY:-:0}
export WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-wayland-0}

# Запуск D-Bus если не запущен
if [ -z "$DBUS_SESSION_BUS_ADDRESS" ]; then
    eval $(dbus-launch --sh-syntax)
fi

# Запуск gnome-keyring-daemon для libsecret
if [ -z "$GNOME_KEYRING_CONTROL" ]; then
    eval $(gnome-keyring-daemon --start --components=secrets 2>/dev/null)
    export GNOME_KEYRING_CONTROL
fi

# Настройка интеграции с Windows для открытия ссылок и файлов
# Используем наш wrapper xdg-open для всех типов файлов и URL

# Добавляем ~/.local/bin в начало PATH, чтобы наш xdg-open имел приоритет
export PATH="$HOME/.local/bin:$PATH"

# Проверка VPN
echo "Проверка VPN..."
VPN_STATUS=$($HOME/.local/bin/check-vpn.sh)

if [ "$VPN_STATUS" = "VPN" ]; then
    echo "⚠️  VPN ОБНАРУЖЕН!"
    echo "Max запускается в OFFLINE режиме (без доступа к сети)"
    echo "Для использования Max отключите VPN"
    echo ""
    
    # Запуск Max через firejail БЕЗ сети
    firejail --profile=/etc/firejail/max.profile --net=none /usr/bin/max "$@"
else
    echo "✓ VPN не обнаружен, Max запускается в обычном режиме"
    echo ""
    
    # Запуск Max через firejail С сетью в фоне
    firejail --profile=/etc/firejail/max.profile /usr/bin/max "$@" &
    MAX_PID=$!
    
    # Запускаем VPN watchdog для мониторинга VPN во время работы
    $HOME/.local/bin/vpn-watchdog.sh $MAX_PID &
    WATCHDOG_PID=$!
    
    # Ждём завершения Max
    wait $MAX_PID
    
    # Останавливаем watchdog если Max закрылся
    kill $WATCHDOG_PID 2>/dev/null
fi
EOF

chmod +x ~/.local/bin/start-max.sh
echo "✓ Скрипт запуска обновлён"

echo ""
echo "========================================="
echo "✓ Изоляция настроена успешно!"
echo "========================================="
echo ""
echo "Что настроено:"
echo "  • Firejail изоляция файловой системы"
echo "  • Доступ только к: Downloads, .local/share/ONEME, .config/Max"
echo "  • Автоопределение VPN (включая AmneziaVPN)"
echo "  • Блокировка сети Max при активном VPN"
echo ""
echo "Для запуска Max используйте: start-max.sh"
echo ""
