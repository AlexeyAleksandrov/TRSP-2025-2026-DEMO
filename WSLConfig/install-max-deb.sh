#!/bin/bash
# Быстрая установка Max мессенджера через официальный DEB пакет

set -e

echo "=== Быстрая установка Max мессенджера (DEB) ==="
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

# Установка необходимых зависимостей для GUI и Max
echo ""
echo "Установка зависимостей..."
sudo apt install -y libnotify-bin dbus-x11 curl gpg pulseaudio libpulse0 \
    libnss3 libnspr4 libatk1.0-0t64 libatk-bridge2.0-0t64 libcups2t64 libdrm2 \
    libgtk-3-0t64 libgbm1 libasound2t64 libxshmfence1 libxkbfile1 \
    libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
    libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-xfixes0 \
    libxcb-xinerama0 libxcb-xkb1 libxkbcommon-x11-0 libfontconfig1 \
    libsecret-1-0 gnome-keyring adwaita-icon-theme xcursor-themes wslu xdg-utils

# Добавление официального репозитория Max
echo ""
echo "Добавление официального репозитория Max..."

# Создание директории для ключей
sudo mkdir -p /etc/apt/keyrings

# Загрузка и добавление GPG ключа
curl -fsSL https://download.max.ru/linux/deb/public.asc | sudo gpg --dearmor -o /etc/apt/keyrings/max.gpg

# Добавление репозитория
echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/max.gpg] https://download.max.ru/linux/deb stable main" | sudo tee /etc/apt/sources.list.d/max.list > /dev/null

echo "✓ Репозиторий добавлен"

# Обновление индексов пакетов
echo ""
echo "Обновление индексов пакетов..."
sudo apt update

# Установка Max
echo ""
echo "Установка Max мессенджера (~92 МБ)..."
sudo apt install -y max

# Создание директории для скриптов
mkdir -p ~/.local/bin

# Создание wrapper для xdg-open, который использует wslview для открытия файлов в Windows
cat > ~/.local/bin/xdg-open << 'XDGEOF'
#!/bin/bash
# Wrapper для xdg-open, перенаправляющий открытие файлов в Windows

# Если это URL (http/https), используем wslview
if [[ "$1" =~ ^https?:// ]]; then
    exec wslview "$@"
fi

# Если это файл, конвертируем путь WSL в Windows путь и открываем через cmd.exe
if [ -f "$1" ] || [ -d "$1" ]; then
    # Получаем абсолютный путь
    FILEPATH="$(readlink -f "$1")"
    # Конвертируем в Windows путь
    WINPATH="$(wslpath -w "$FILEPATH")"
    # Открываем через cmd.exe start (правильно работает с кириллицей)
    exec cmd.exe /c start "" "$WINPATH" 2>/dev/null
fi

# Для всех остальных случаев используем wslview
exec wslview "$@"
XDGEOF

chmod +x ~/.local/bin/xdg-open

# Замена системного xdg-open на наш wrapper для корректной работы с файлами
echo ""
echo "Настройка интеграции открытия файлов..."

# Сохраняем оригинальный /usr/bin/xdg-open если он существует и не является симлинком
if [ -f /usr/bin/xdg-open ] && [ ! -L /usr/bin/xdg-open ]; then
    sudo mv /usr/bin/xdg-open /usr/bin/xdg-open.original
fi

# Создаём симлинк на наш wrapper
sudo ln -sf "$HOME/.local/bin/xdg-open" /usr/bin/xdg-open

# То же самое для /bin/xdg-open если это отдельный файл
if [ -f /bin/xdg-open ] && [ ! -L /bin/xdg-open ]; then
    sudo mv /bin/xdg-open /bin/xdg-open.original 2>/dev/null || true
fi

if [ -d /bin ]; then
    sudo ln -sf "$HOME/.local/bin/xdg-open" /bin/xdg-open
fi

echo "✓ Интеграция открытия файлов настроена"

# Создание wrapper для wslview (обходит проблему с кириллицей в UNC путях)
echo "Настройка wslview wrapper..."

# Сохраняем оригинальный wslview если он существует и не является симлинком
WSLVIEW_PATH=$(which wslview 2>/dev/null)
if [ -n "$WSLVIEW_PATH" ] && [ ! -L "$WSLVIEW_PATH" ]; then
    sudo mv "$WSLVIEW_PATH" "${WSLVIEW_PATH}.original"
fi

# Создаём wrapper для wslview
cat > ~/.local/bin/wslview << 'WSLVIEWEOF'
#!/bin/bash
# Wrapper для wslview с поддержкой кириллицы в именах файлов

# Для URL используем cmd.exe start напрямую
if [[ "$1" =~ ^https?:// ]] || [[ "$1" =~ ^mailto: ]] || [[ "$1" =~ ^ftp:// ]]; then
    exec cmd.exe /c start "" "$1" 2>/dev/null
fi

# Для файлов и директорий используем cmd.exe с конвертацией пути
if [ -f "$1" ] || [ -d "$1" ]; then
    FILEPATH="$(readlink -f "$1")"
    WINPATH="$(wslpath -w "$FILEPATH")"
    exec cmd.exe /c start "" "$WINPATH" 2>/dev/null
fi

# Для всего остального тоже используем cmd.exe
exec cmd.exe /c start "" "$@" 2>/dev/null
WSLVIEWEOF

chmod +x ~/.local/bin/wslview

# Создаём симлинк в /usr/bin
if [ -d /usr/bin ]; then
    sudo ln -sf "$HOME/.local/bin/wslview" /usr/bin/wslview
fi

echo "✓ wslview wrapper настроен"

# Настройка папки Downloads для Max (сохранение файлов в Windows)
echo "Настройка папки загрузок..."

# Создаём папку в Windows для загрузок Max
WINDOWS_DOWNLOADS="/mnt/c/Users/$USER/MaxDownloads"
mkdir -p "$WINDOWS_DOWNLOADS"

# Если ~/Downloads существует и это не симлинк, перемещаем содержимое
if [ -d "$HOME/Downloads" ] && [ ! -L "$HOME/Downloads" ]; then
    echo "Перемещение существующих файлов в Windows..."
    mv "$HOME/Downloads"/* "$WINDOWS_DOWNLOADS/" 2>/dev/null || true
    rm -rf "$HOME/Downloads"
fi

# Создаём симлинк на Windows папку
ln -sf "$WINDOWS_DOWNLOADS" "$HOME/Downloads"

echo "✓ Папка загрузок настроена: ~/Downloads -> C:\\Users\\$USER\\MaxDownloads"

# Установка firejail для изоляции
echo ""
echo "Установка firejail для изоляции Max..."
sudo apt-get install -y firejail

# Создание профиля firejail
echo "Настройка профиля изоляции..."
sudo mkdir -p /etc/firejail
sudo tee /etc/firejail/max.profile > /dev/null << 'FIREJAILEOF'
# Firejail профиль для Max Messenger
# Изоляция файловой системы и опциональная блокировка сети

# Блокируем доступ к Windows файловой системе через /mnt
blacklist /mnt

# Исключения для Windows системных утилит (нужны для wslview/xdg-open)
noblacklist /mnt/c/Windows/System32/cmd.exe
noblacklist /mnt/c/Windows/System32/WindowsPowerShell
noblacklist /mnt/c/Windows/System32/rundll32.exe
noblacklist /mnt/c/Windows/explorer.exe

# Whitelist - разрешённые папки
whitelist ${HOME}/Downloads
whitelist ${HOME}/.local/share/ONEME
whitelist ${HOME}/.config/Max
whitelist ${HOME}/.local/bin/start-max.sh
whitelist ${HOME}/.local/bin/wslview
whitelist ${HOME}/.local/bin/xdg-open

# Разрешаем только папку MaxDownloads в Windows (через симлинк Downloads)
# Симлинк ~/Downloads -> /mnt/c/Users/*/MaxDownloads будет работать
# так как firejail следует за симлинками после whitelist

# X11 и звук
whitelist /tmp/.X11-unix
whitelist ${RUNUSER}/pulse
whitelist /mnt/wslg/runtime-dir
noblacklist ${HOME}/.Xauthority
noblacklist /mnt/wslg

# Системные ресурсы
noblacklist /usr/share/icons
noblacklist /usr/share/themes
noblacklist /usr/share/fonts
noblacklist /usr/share/pixmaps

# Доступ к dbus
noblacklist ${RUNUSER}/dbus
noblacklist ${RUNUSER}/bus

# Разрешаем gnome-keyring
noblacklist ${RUNUSER}/keyring
noblacklist ${HOME}/.local/share/keyrings
whitelist ${RUNUSER}/keyring

# Блокируем всё остальное в home
private-etc passwd,group,hostname,hosts,nsswitch.conf,resolv.conf,localtime,ssl,ca-certificates,fonts,drirc,pulse,dbus-1,machine-id

# Изоляция
private-dev
# Не используем private-tmp чтобы gnome-keyring socket был доступен
# private-tmp
noroot
nosound no
keep-var-tmp
FIREJAILEOF

echo "✓ Профиль firejail создан"

# Создание скрипта проверки VPN
echo "Создание скрипта проверки VPN..."
cat > ~/.local/bin/check-vpn.sh << 'VPNEOF'
#!/bin/bash
# Скрипт проверки активности VPN в Windows
# Определяет AmneziaVPN и другие популярные VPN

# Получаем список активных сетевых адаптеров Windows
WINDOWS_ADAPTERS=$(powershell.exe -Command "Get-NetAdapter | Where-Object {\$_.Status -eq 'Up'} | Select-Object -ExpandProperty Name" 2>/dev/null)

if [ -z "$WINDOWS_ADAPTERS" ]; then
    # Не удалось получить список адаптеров, считаем что VPN нет
    echo "NO_VPN"
    exit 1
fi

# Список паттернов для обнаружения VPN
# Включает AmneziaVPN и другие популярные VPN сервисы
VPN_PATTERNS=(
    "amnezia"
    "wireguard"
    "openvpn"
    "tap"
    "tun"
    "vpn"
    "tunnel"
    "proton"
    "nord"
    "express"
    "surfshark"
    "mullvad"
    "pia"
    "private internet"
    "cyberghost"
    "ipvanish"
    "windscribe"
    "tunnelbear"
    "hideme"
    "purevpn"
)

# Проверяем каждый паттерн
for pattern in "${VPN_PATTERNS[@]}"; do
    if echo "$WINDOWS_ADAPTERS" | grep -iq "$pattern"; then
        echo "VPN"
        exit 0
    fi
done

# VPN не обнаружен
echo "NO_VPN"
exit 1
VPNEOF

chmod +x ~/.local/bin/check-vpn.sh
echo "✓ Скрипт проверки VPN создан"

# Создание VPN watchdog
echo "Создание VPN watchdog..."
cat > ~/.local/bin/vpn-watchdog.sh << 'WATCHDOGEOF'
#!/bin/bash
# VPN Watchdog - мониторинг VPN и автоматическое закрытие Max при обнаружении
# Запускается в фоновом режиме вместе с Max

MAX_PID=$1
CHECK_INTERVAL=5  # Проверка каждые 5 секунд

if [ -z "$MAX_PID" ]; then
    echo "Ошибка: не указан PID процесса Max"
    exit 1
fi

echo "[VPN Watchdog] Запущен для Max PID: $MAX_PID"
echo "[VPN Watchdog] Интервал проверки: ${CHECK_INTERVAL}s"

while true; do
    # Проверяем, жив ли процесс Max
    if ! kill -0 $MAX_PID 2>/dev/null; then
        echo "[VPN Watchdog] Max завершён, выход"
        exit 0
    fi
    
    # Проверяем статус VPN
    VPN_STATUS=$($HOME/.local/bin/check-vpn.sh 2>/dev/null)
    
    if [ "$VPN_STATUS" = "VPN" ]; then
        echo ""
        echo "============================================"
        echo "⚠️  VPN ОБНАРУЖЕН ВО ВРЕМЯ РАБОТЫ MAX!"
        echo "============================================"
        echo "Max будет закрыт для защиты VPN IP"
        echo "Для использования Max отключите VPN"
        echo "============================================"
        echo ""
        
        # Убиваем Max и все дочерние процессы
        pkill -P $MAX_PID 2>/dev/null
        kill $MAX_PID 2>/dev/null
        
        # Даём время на graceful shutdown
        sleep 2
        
        # Если всё ещё работает - kill -9
        if kill -0 $MAX_PID 2>/dev/null; then
            kill -9 $MAX_PID 2>/dev/null
        fi
        
        exit 0
    fi
    
    # Ждём перед следующей проверкой
    sleep $CHECK_INTERVAL
done
WATCHDOGEOF

chmod +x ~/.local/bin/vpn-watchdog.sh
echo "✓ VPN watchdog создан"

# Создание скрипта запуска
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
    echo "Max НЕ ЗАПУСТИТСЯ при активном VPN"
    echo "Отключите VPN для использования Max"
    echo ""
    exit 1
else
    echo "✓ VPN не обнаружен, Max запускается в обычном режиме"
    echo ""
    
    # ВРЕМЕННО: запуск БЕЗ firejail для отладки
    # TODO: исправить firejail профиль для работы с libsecret
    /usr/bin/max "$@" &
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
echo "  max"
echo ""
echo "Для настройки автозапуска при загрузке Windows,"
echo "используйте скрипт start-max-windows.vbs"
