#!/usr/bin/env bash
set -eu
case "${1:---check}" in
    --help|-h) echo 'Usage: setup-linux.sh [--check|--install]'; exit 0;;
    --check|--install) mode="${1:---check}";;
    *) echo 'Unknown option. Use --help.' >&2; exit 2;;
esac
[ "$#" -le 1 ] || { echo 'Only one option is supported.' >&2; exit 2; }
[ "$(uname -s)" = Linux ] || { echo 'Linux only.' >&2; exit 2; }
packages=()
if ! command -v sshd >/dev/null 2>&1 && [ ! -x /usr/sbin/sshd ]; then packages+=(openssh-server); fi
if ! command -v tmux >/dev/null 2>&1; then packages+=(tmux); fi
if ! command -v mosh-server >/dev/null 2>&1; then packages+=(mosh); fi
if [ "${#packages[@]}" -eq 0 ]; then
    echo 'All recommended server executables are already present.'
    exit 0
fi
printf 'Missing recommended packages: %s\n' "${packages[*]}"
if [ "$mode" = --check ]; then
    echo 'Read-only check. No packages installed.'
    exit 1
fi
if ! command -v apt-get >/dev/null 2>&1 || [ ! -r /etc/os-release ]; then
    echo 'Automatic install supports Debian/Ubuntu only.' >&2; exit 2
fi
# shellcheck disable=SC1091
. /etc/os-release
case "${ID:-}" in debian|ubuntu) ;; *) echo 'Automatic install supports Debian/Ubuntu only.' >&2; exit 2;; esac
echo 'Package installation can start distribution-managed services. Review the APT confirmation.'
if [ "$(id -u)" -eq 0 ]; then
    apt-get install "${packages[@]}"
else
    sudo apt-get install "${packages[@]}"
fi
echo 'Run doctor.sh and verify the phone connection; installation alone is not acceptance.'
