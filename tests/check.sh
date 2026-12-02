#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
bash -n scripts/doctor.sh scripts/setup-linux.sh
bash scripts/setup-linux.sh --help | grep -F -- '--check|--install'
if bash scripts/setup-linux.sh --unexpected >/dev/null 2>&1; then
    echo 'Unexpected option accepted' >&2; exit 1
fi
rc=0
bash scripts/setup-linux.sh --check || rc=$?
[ "$rc" -eq 0 ] || [ "$rc" -eq 1 ]
rc=0
bash scripts/doctor.sh || rc=$?
[ "$rc" -eq 0 ] || [ "$rc" -eq 1 ]
echo 'PASS: shell syntax, option validation, and read-only checks'
