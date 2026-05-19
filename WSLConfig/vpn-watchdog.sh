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
