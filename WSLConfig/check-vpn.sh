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
