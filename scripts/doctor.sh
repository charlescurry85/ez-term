#!/usr/bin/env bash
set -u
missing=0
check() {
    local name="$1" fallback="$2"
    if command -v "$name" >/dev/null 2>&1 || { [ -n "$fallback" ] && [ -x "$fallback" ]; }; then
        printf '%s: present\n' "$name"
    else
        printf '%s: missing\n' "$name"
        missing=1
    fi
}
check ssh ''
check sshd /usr/sbin/sshd
check tmux ''
if command -v mosh-server >/dev/null 2>&1; then echo 'mosh-server: present'; else echo 'mosh-server: optional, missing'; fi
if command -v tailscale >/dev/null 2>&1; then echo 'tailscale: present (route not verified)'; else echo 'tailscale: optional, missing'; fi
if command -v systemctl >/dev/null 2>&1; then
    if systemctl is-active --quiet ssh 2>/dev/null || systemctl is-active --quiet sshd 2>/dev/null; then
        echo 'SSH service: active'
    else
        echo 'SSH service: not confirmed active'
    fi
fi
if command -v tmux >/dev/null 2>&1; then
    value=$(tmux show-options -gv history-limit 2>/dev/null || true)
    case "$value" in ''|*[!0-9]*) echo 'tmux default history: no running server confirmed';; *) printf 'tmux default history: %s\n' "$value";; esac
fi
echo 'Phone connectivity, key authorization and host identity require separate verification.'
exit "$missing"
