#!/usr/bin/env bash

apt install -y wget python3-dbus dbus-bin python3
wget "https://raw.githubusercontent.com/TiagoDGomes/disable-kscreenlocker/refs/heads/main/kde-lock-to-sddm.py" -O /usr/local/bin/kde-lock-to-sddm.py
chmod +x /usr/local/bin/kde-lock-to-sddm.py

mkdir -p "/etc/systemd/user"
cat > "/etc/systemd/user/kde-lock-to-sddm.service" << EOF
[Unit]
Description=KDE Screen Lock to SDDM Greeter
PartOf=graphical-session.target
After=graphical-session.target

[Service]
Type=simple
ExecStart=python3 /usr/local/bin/kde-lock-to-sddm.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=graphical-session.target
EOF


systemctl daemon-reload
systemctl --global enable kde-lock-to-sddm.service
