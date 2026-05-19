# Firejail профиль для Max Messenger
# Изоляция файловой системы и опциональная блокировка сети

# Отключаем сетевой доступ (будет управляться через --net=none при VPN)
# Эта опция переопределяется флагом командной строки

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
