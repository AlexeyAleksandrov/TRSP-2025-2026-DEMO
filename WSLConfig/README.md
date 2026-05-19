# Установка Max Мессенджера в WSL

Комплексное решение для запуска Max мессенджера в WSL с графическим интерфейсом, уведомлениями и автозапуском при загрузке Windows.

## Требования

- **Windows 11** или **Windows 10 (версия 22H2+)** с WSLg (поддержка GUI по умолчанию)
- **WSL2** с установленным дистрибутивом Linux (например, Ubuntu)
- Номер телефона из поддерживаемых стран для регистрации в Max

## Преимущества решения

✅ **Изоляция** - приложение работает в изолированной среде WSL  
✅ **GUI** - полноценный графический интерфейс через WSLg  
✅ **Уведомления** - поддержка системных уведомлений  
✅ **Автозапуск** - запуск при загрузке Windows  
✅ **Безопасность** - запуск через Flatpak с песочницей  

## Установка

### Выбор метода установки

Max можно установить двумя способами:

| Метод | Размер загрузки | Скорость | Изоляция | Рекомендация |
|-------|-----------------|----------|----------|--------------|
| **DEB пакет** | ~92 МБ | Быстро (2-5 мин) | Средняя | ✅ **Рекомендуется** |
| **Flatpak** | ~1.2 ГБ | Медленно (10-20 мин) | Максимальная | Для параноиков |

### Шаг 1А: Установка Max через DEB (быстро, рекомендуется)

Откройте терминал WSL и выполните:

```bash
cd /mnt/c/Users/ASUS/PycharmProjects/WSLConfig
chmod +x install-max-deb.sh
./install-max-deb.sh
```

**Преимущества:**
- ⚡ **Быстро** - всего ~92 МБ загрузки
- 📦 Официальный репозиторий Max
- 🔄 Автоматические обновления через `apt`
- 🚀 Установка за 2-5 минут

Скрипт автоматически:
- Добавит официальный репозиторий Max
- Установит Max мессенджер (~92 МБ)
- Создаст скрипт запуска с поддержкой уведомлений

### Шаг 1Б: Установка Max через Flatpak (медленно, максимальная изоляция)

Если вам нужна максимальная песочница и изоляция:

```bash
cd /mnt/c/Users/ASUS/PycharmProjects/WSLConfig
chmod +x install-max.sh
./install-max.sh
```

**Преимущества:**
- 🔒 Максимальная изоляция (Flatpak sandbox)
- 🛡️ Строгие разрешения доступа

**Недостатки:**
- 🐌 Медленная загрузка (~1.2 ГБ, скорость 1-3 МБ/с)
- ⏱️ Установка 10-20 минут

> **Примечание:** Flatpak скачивает runtime-компоненты (~1.2 ГБ). Скорость ограничена CDN Flathub. Это нормально - процесс идет корректно.

### Шаг 2: Первый запуск

После установки, перезапустите терминал WSL или выполните:

```bash
source ~/.bashrc
```

Затем запустите Max:

```bash
start-max.sh
```

Или напрямую:

```bash
flatpak run ru.max.MAX
```

### Шаг 3: Настройка автозапуска в Windows

Вернитесь в Windows PowerShell (откройте PowerShell **от имени администратора** в этой папке):

```powershell
# Включить автозапуск
.\setup-autostart.ps1 -Enable

# Проверить статус
.\setup-autostart.ps1 -Status

# Отключить автозапуск (если нужно)
.\setup-autostart.ps1 -Disable
```

## Использование

### Запуск из WSL

```bash
start-max.sh
```

### Запуск из Windows

Двойной клик на один из файлов:
- `start-max-windows.vbs` - запуск без окна консоли (рекомендуется)
- `start-max-windows.bat` - запуск с окном консоли

### Автозапуск

После выполнения `setup-autostart.ps1 -Enable`, Max будет автоматически запускаться при загрузке Windows в фоновом режиме.

## Настройка для других дистрибутивов WSL

Если вы используете не Ubuntu, а другой дистрибутив WSL:

1. Откройте `start-max-windows.vbs` в текстовом редакторе
2. Замените `Ubuntu` на название вашего дистрибутива (например, `Debian`, `kali-linux`)
3. Сохраните изменения

То же самое для `start-max-windows.bat`.

Проверить название дистрибутива можно командой:

```powershell
wsl -l -v
```

## Управление уведомлениями

Уведомления из Max будут отображаться через WSLg. Для корректной работы убедитесь, что:

1. WSLg запущен (обычно запускается автоматически)
2. В настройках Max включены уведомления

## Обновление Max

Для обновления Max до последней версии выполните в WSL:

```bash
flatpak update ru.max.MAX
```

Или обновите все Flatpak приложения:

```bash
flatpak update
```

## Удаление

### Удаление Max из WSL

```bash
flatpak uninstall ru.max.MAX
```

### Отключение автозапуска

```powershell
.\setup-autostart.ps1 -Disable
```
## Безопасность и изоляция

### Изоляция файловой системы

Max запускается в изолированном окружении через **firejail**. Доступ разрешён только к:
- `~/Downloads` - загрузки (симлинк на `C:\Users\<USER>\MaxDownloads`)
- `~/.local/share/ONEME` - данные приложения
- `~/.config/Max` - настройки

**Заблокировано:**
- Вся файловая система `/mnt` (весь Windows диск C:, D:, и т.д.)
- Доступ к `/home` других пользователей
- Системные папки `/root`, `/etc`, `/var`

Max **не может обнаружить** VPN конфигурации, ключи, или другие файлы в Windows.

### Защита от утечки VPN

Скрипт автоматически определяет активные VPN-соединения (включая AmneziaVPN) и блокирует доступ Max к сети:

**Как работает:**
1. При запуске `start-max.sh` проверяет Windows сетевые адаптеры
2. Если VPN обнаружен → Max запускается **без доступа к интернету** (offline режим)
3. Если VPN нет → Max работает нормально + запускается **VPN watchdog**
4. Watchdog проверяет VPN каждые 5 секунд во время работы Max
5. При обнаружении VPN → Max **автоматически закрывается**

**Поддерживаемые VPN:**
AmneziaVPN, WireGuard, OpenVPN, ProtonVPN, NordVPN, ExpressVPN, Surfshark, Mullvad и другие.

**Важно:** 
- Max автоматически закроется, если вы включите VPN во время его работы
- Защита работает в реальном времени, без задержек

### Ручная настройка изоляции

Если нужно настроить изоляцию на существующей установке:

```bash
cd /mnt/c/Users/<USERNAME>/PycharmProjects/WSLConfig
chmod +x setup-isolation.sh
./setup-isolation.sh
```

## Известные ограничения

### Открытие файлов из Max в WSL

**Проблема**: При клике на файлы в Max (например, PDF, изображения) они не открываются в Windows приложениях.

**Причина**: Max использует внутренний Electron API (`shell.openPath()`), который не интегрируется с Windows из WSL окружения.

**Решение**: Файлы сохраняются в папку `C:\Users\<USERNAME>\MaxDownloads` (через симлинк `~/Downloads`). Для открытия файлов:

1. Откройте папку `C:\Users\<USERNAME>\MaxDownloads` в Windows Explorer
2. Дважды кликните на нужный файл для открытия в Windows приложении

Ссылки (URLs) открываются корректно в браузере Windows.

## Устранение неполадок

### Max не запускается

1. Проверьте, что WSL2 установлен и работает:
   ```powershell
   wsl --status
   ```

2. Проверьте версию WSL:
   ```powershell
   wsl --version
   ```

3. Убедитесь, что WSLg поддерживается (Windows 11 или Windows 10 22H2+)

### Нет GUI

Если GUI не работает, попробуйте перезапустить WSL:

```powershell
wsl --shutdown
wsl
```

### Уведомления не работают

Проверьте, что dbus запущен:

```bash
echo $DBUS_SESSION_BUS_ADDRESS
```

Если пусто, перезапустите Max через скрипт `start-max.sh`.

### Ошибка "Unable to connect to system bus"

Если вы получили ошибку при установке:
```
Error: Unable to connect to system bus
error: Failed to install org.freedesktop.Platform: Unable to connect to system bus
```

Это происходит потому, что WSL не имеет системной D-Bus шины по умолчанию. **Скрипт уже обновлен** для использования пользовательского режима Flatpak.

**Решение:**

1. Очистите неудачную установку:
```bash
# Удалите системные репозитории Flatpak (если были добавлены)
sudo flatpak remote-delete flathub 2>/dev/null || true

# Удалите частично установленные пакеты
sudo flatpak uninstall --unused -y 2>/dev/null || true
```

2. Запустите обновленный скрипт установки заново:
```bash
cd /mnt/c/Users/ASUS/PycharmProjects/WSLConfig
./install-max.sh
```

Теперь установка будет использовать **пользовательский режим** (`--user`), который не требует системной D-Bus шины.

### Ошибка "XDG_RUNTIME_DIR can be written by others"

Если при запуске D-Bus вы видите:
```
dbus[xxxx]: Unable to set up transient service directory: XDG_RUNTIME_DIR "/mnt/wslg/runtime-dir" can be written by others (mode 040777)
```

Это происходит из-за небезопасных прав доступа к директории WSLg. **Скрипт уже обновлен** для создания безопасной пользовательской директории.

**Решение:**

Просто запустите обновленный скрипт установки напрямую:
```bash
cd /mnt/c/Users/ASUS/PycharmProjects/WSLConfig
./install-max.sh
```

Скрипт автоматически:
- Создаст безопасную директорию `/tmp/runtime-$(id -u)` с правами 700
- Установит `XDG_RUNTIME_DIR` на эту директорию
- Инициализирует D-Bus сессию с правильными правами

**Не нужно** запускать `eval $(dbus-launch --sh-syntax)` вручную - скрипт сделает это сам!

### Ошибка "Could not connect: No such file or directory"

Если установка прогрессирует, но завершается с ошибкой:
```
Error: Could not connect: No such file or directory
error: Failed to install ru.max.MAX: Could not connect: No such file or directory
```

Это означает, что D-Bus сессия не была инициализирована или прервалась во время установки. **Скрипт уже обновлен** для автоматической инициализации D-Bus.

**Решение:**

1. Очистите частично установленные пакеты:
```bash
flatpak uninstall --user --unused -y 2>/dev/null || true
```

2. Запустите обновленный скрипт установки:
```bash
cd /mnt/c/Users/ASUS/PycharmProjects/WSLConfig
./install-max.sh
```

Скрипт теперь автоматически настроит правильное окружение перед установкой.

### Ошибка "error while loading shared libraries"

Если при запуске Max вы видите ошибки о недостающих библиотеках:
```
libpulse.so.0: cannot open shared object file
libsmime3.so: cannot open shared object file
libnspr4.so: cannot open shared object file
```

**Решение:**

Установите все необходимые библиотеки одной командой:
```bash
sudo apt install -y pulseaudio libpulse0 libnss3 libnspr4 \
    libatk1.0-0t64 libatk-bridge2.0-0t64 libcups2t64 libdrm2 \
    libgtk-3-0t64 libgbm1 libasound2t64 libxshmfence1 libxkbfile1 \
    libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
    libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-xfixes0 \
    libxcb-xinerama0 libxcb-xkb1 libxkbcommon-x11-0 libfontconfig1 \
    libsecret-1-0 gnome-keyring adwaita-icon-theme xcursor-themes wslu
```

После этого запустите Max:
```bash
start-max.sh
```

Или напрямую:
```bash
max
```

> **Примечание:** Скрипт `install-max-deb.sh` уже обновлен и включает все эти зависимости для новых установок.

> **О предупреждениях PulseAudio/systemd:** Сообщения "Failed to send reload request" и "could not determine current runlevel" при установке PulseAudio - это нормально для WSL (нет systemd). Они не влияют на работу Max.

### Ошибка "libsecret unavailable"

Если Max крашится с ошибкой:
```
[Fatal] [oneme-messenger]Application crashed, exception - libsecret unavailable.
Remote error from secret service: org.freedesktop.secrets was not provided
```

Max требует gnome-keyring для безопасного хранения учетных данных.

**Решение:**

1. Установите необходимые пакеты:
```bash
sudo apt install -y libsecret-1-0 gnome-keyring
```

2. Обновите скрипт запуска:
```bash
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

# Запуск gnome-keyring-daemon для libsecret
if [ -z "$GNOME_KEYRING_CONTROL" ]; then
    eval $(gnome-keyring-daemon --start --components=secrets 2>/dev/null)
    export GNOME_KEYRING_CONTROL
fi

# Настройка интеграции с Windows для открытия ссылок и файлов
# wslview из пакета wslu открывает URL и файлы через Windows
export BROWSER=wslview

# Запуск Max
echo "Запуск Max мессенджера..."
/usr/bin/max "$@"
EOF

chmod +x ~/.local/bin/start-max.sh
```

3. Запустите Max:
```bash
start-max.sh
```

### Открытие ссылок и файлов в Windows

По умолчанию скрипт настроен для открытия ссылок и файлов в Windows (а не в WSL).

**Как это работает:**

- Ссылки из Max открываются в вашем браузере Windows по умолчанию
- Файлы (PDF, изображения и т.д.) открываются приложениями Windows по умолчанию
- Используется утилита `wslview` из пакета `wslu`
- Создается wrapper для `xdg-open`, перенаправляющий открытие файлов в Windows

**Если файлы не открываются:**

1. Установите необходимые пакеты:
```bash
sudo apt install -y wslu xdg-utils
```

2. Создайте wrapper для `xdg-open`:
```bash
mkdir -p ~/.local/bin

cat > ~/.local/bin/xdg-open << 'EOF'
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
EOF

chmod +x ~/.local/bin/xdg-open
```

3. Обновите скрипт запуска Max:
```bash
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

# Запуск gnome-keyring-daemon для libsecret
if [ -z "$GNOME_KEYRING_CONTROL" ]; then
    eval $(gnome-keyring-daemon --start --components=secrets 2>/dev/null)
    export GNOME_KEYRING_CONTROL
fi

# Настройка интеграции с Windows для открытия ссылок и файлов
# wslview из пакета wslu открывает URL и файлы через Windows
export BROWSER=wslview

# Добавляем ~/.local/bin в начало PATH, чтобы наш xdg-open имел приоритет
export PATH="$HOME/.local/bin:$PATH"

# Запуск Max
echo "Запуск Max мессенджера..."
/usr/bin/max "$@"
EOF

chmod +x ~/.local/bin/start-max.sh
```

4. Перезапустите Max:
```bash
start-max.sh
```

Теперь при клике на файлы в Max или кнопке "Показать файл", они будут открываться в приложениях Windows.

**Альтернатива:** Если хотите открывать файлы в Linux-приложениях внутри WSL, удалите `~/.local/bin/xdg-open` и установите необходимые приложения (например, `evince` для PDF).

### Невидимый курсор в окне Max

Если курсор мыши невидим в окне Max (но кнопки реагируют на наведение):

**Решение:**

Установите темы курсоров:
```bash
sudo apt install -y adwaita-icon-theme xcursor-themes
```

Перезапустите Max:
```bash
start-max.sh
```

Это устанавливает стандартные темы курсоров GNOME и X11, которые WSLg может корректно отображать.

### Низкая скорость загрузки Flatpak

**Это нормально!** Flatpak из Flathub обычно загружает со скоростью 1-3 МБ/с, даже при быстром интернет-соединении.

**Причины:**
- Flathub CDN имеет ограничения пропускной способности на соединение
- Flatpak использует однопоточную загрузку (не параллельную)
- Дополнительные накладные расходы WSL сетевого стека
- Процесс загрузки и распаковки ostree-репозиториев медленнее обычных архивов

**Общий объем загрузки для Max:**
- org.freedesktop.Platform.GL (~142 МБ x2)
- org.freedesktop.Platform.Locale (~379 МБ)
- org.freedesktop.Platform.codecs (~14 МБ)
- org.freedesktop.Platform (~253 МБ)
- ru.max.MAX (~298 МБ)
- **Итого: ~1.2 ГБ**

При скорости 1-2 МБ/с установка займет **10-20 минут**. Это нормально - просто дождитесь завершения.

**Альтернативный вариант (не рекомендуется для изоляции):**

Если скорость критична и изоляция WSL не принципиальна, можно установить Max напрямую в Windows с https://max.ru/download - это будет быстрее, но приложение не будет изолировано.

### Конфликт портов или процессов

Проверить запущенные процессы Max:

```bash
ps aux | grep max
```

Завершить процесс при необходимости:

```bash
pkill -f "ru.max.MAX"
```

## Дополнительная информация

- **Официальный сайт Max**: https://max.ru/
- **Справка Max**: https://help.max.ru/
- **Flatpak на Flathub**: https://flathub.org/apps/ru.max.MAX
- **Документация WSLg**: https://github.com/microsoft/wslg

## Структура файлов

```
WSLConfig/
├── README.md                    # Эта инструкция
├── install-max-deb.sh          # ⚡ БЫСТРАЯ установка через DEB (~92 МБ)
├── install-max.sh              # Установка через Flatpak (~1.2 ГБ)
├── start-max-windows.vbs       # VBScript для запуска без консоли
├── start-max-windows.bat       # BAT скрипт для запуска
└── setup-autostart.ps1         # PowerShell управление автозапуском
```

## Лицензия

Это вспомогательные скрипты для установки. Max мессенджер разрабатывается и поддерживается max.ru.

---

**Примечание**: Для регистрации в Max необходим действительный номер мобильного телефона из одной из поддерживаемых стран.
