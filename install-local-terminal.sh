#!/bin/bash
ROOT="$(cd "$(dirname "$0")" && pwd)"
bash "$ROOT/install.sh"
status=$?
printf '\n'
if [ "$status" -ne 0 ]; then
    printf 'Échec de l’installation / Installation failed (exit %s).\n' "$status" >&2
fi
read -r -p 'Entrée pour fermer / Press Enter to close... ' _ || true
exit "$status"
