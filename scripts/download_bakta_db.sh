#!/usr/bin/env bash
# Download Bakta's light database to databases/bakta/ and unpack it.
# Checks the free space first. Safe to run more than once.
set -euo pipefail
cd "$PIXI_PROJECT_ROOT"
DEST="databases/bakta"
DB="$DEST/db-light"
PACKED="$DEST/db-light.tar.xz"
DONE="$DEST/.db-light-complete"
NEED_GB=6

if [ -f "$DONE" ] && [ -d "$DB" ]; then
    echo "Bakta database already set up at $DB - nothing to do"
    exit 0
fi
mkdir -p "$DEST"

# A codespace has a small disk. Remove Pixi's saved installation files, which
# are not needed once the tools are installed. Other computers are left alone.
if [ "${CODESPACES:-}" = "true" ] && command -v pixi >/dev/null; then
    echo "Freeing disk space in this codespace..."
    pixi clean cache --conda --yes >/dev/null 2>&1 || true
fi

# An unpacked folder without the marker may be a download that stopped halfway.
if [ -d "$DB" ]; then
    if bakta --db "$DB" --help >/dev/null 2>&1 && [ -f "$DB/bakta.db" ] && [ -d "$DB/amrfinderplus-db/latest" ]; then
        touch "$DONE"
        echo "Bakta database already set up at $DB - nothing to do"
        exit 0
    fi
    echo "Removing a partly unpacked database..."
    rm -rf "$DB"
fi

free_gb=$(df -Pk "$DEST" | awk 'NR==2 {print int($4/1024/1024)}')
if [ "$free_gb" -lt "$NEED_GB" ]; then
    echo "Not enough disk space: $free_gb GB free, and Bakta needs $NEED_GB GB."
    echo "Nothing has been downloaded. Delete files you do not need, then try again."
    exit 1
fi

if [ -f "$PACKED" ] && bakta_db install --db-file "$PACKED" --output "$DEST"; then
    echo "Used the copy that was already downloaded."
else
    rm -rf "$DB" "$PACKED"
    bakta_db download --type light --output "$DEST"
fi
rm -f "$PACKED"
touch "$DONE"
echo "Bakta database ready at $DB"
