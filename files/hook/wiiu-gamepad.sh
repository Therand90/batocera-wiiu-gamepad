#!/bin/bash

EVENT="${1:-}"
SYSTEM="${2:-}"
BASE='/userdata/system/wiiu-gamepad'

[ "$SYSTEM" = 'wiiu' ] || exit 0

case "$EVENT" in
    gameStart)
        # Batocera may already have loaded the game configuration. This
        # fallback repairs the next launch; boot-time repair is primary.
        mkdir -p "$BASE/logs"
        python3 "$BASE/bin/ensure_settings.py" >>"$BASE/logs/settings.log" 2>&1 || true
        "$BASE/bin/session-start.sh"
        ;;
    gameStop)  "$BASE/bin/session-stop.sh" ;;
esac
