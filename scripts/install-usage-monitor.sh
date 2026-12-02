#!/usr/bin/env bash
set -eu
umask 077
root="$HOME/.local/share/ez-term"
config="$HOME/.config/ez-term/accounts.json"
units="$HOME/.config/systemd/user"
case "${1:---check}" in
 --check) systemctl --user status ez-term-usage.timer --no-pager || true; test -r "$config" && echo 'Account config exists'; exit 0;;
 --disable) systemctl --user disable --now ez-term-usage.timer; exit 0;;
 --enable) ;;
 *) echo 'Usage: install-usage-monitor.sh --check|--enable|--disable' >&2; exit 2;;
esac
test -r "$config" || { echo 'Create local accounts.json first; see docs/USAGE.md'; exit 1; }
mkdir -p "$root" "$units"
for file in "$root/usage-monitor.py" "$units/ez-term-usage.service" "$units/ez-term-usage.timer"; do
 if test -e "$file"; then cp -p "$file" "$file.backup.$(date +%s%N)"; fi
done
install -m 700 "$(dirname "$0")/usage-monitor.py" "$root/usage-monitor.py"
cat > "$units/ez-term-usage.service" <<'EOF'
[Unit]
Description=EZ Term read-only account usage
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 %h/.local/share/ez-term/usage-monitor.py
Environment=PATH=%h/.local/bin:/usr/local/bin:/usr/bin:/bin
TimeoutStartSec=240
UMask=0077
EOF
cat > "$units/ez-term-usage.timer" <<'EOF'
[Unit]
Description=Refresh EZ Term account usage every five minutes
[Timer]
OnCalendar=*:0/5
Persistent=true
Unit=ez-term-usage.service
[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now ez-term-usage.timer
systemctl --user start ez-term-usage.service
