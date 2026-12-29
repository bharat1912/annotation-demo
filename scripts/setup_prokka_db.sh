#!/usr/bin/env bash
# Copy Prokka's bundled database to databases/prokka/ and link to it.
# Safe to run more than once.
set -euo pipefail
ENV_DB="$PIXI_PROJECT_ROOT/.pixi/envs/env-prokka/db"
DEST="$PIXI_PROJECT_ROOT/databases/prokka"

if [ -L "$ENV_DB" ] && [ -d "$DEST/kingdom" ]; then
    echo "Prokka database already set up at databases/prokka/ - nothing to do"
    exit 0
fi
if [ -L "$ENV_DB" ]; then
    echo "Link exists but the database is missing. Reset with:"
    echo "  pixi clean -e env-prokka && pixi install -e env-prokka"
    exit 1
fi
mkdir -p "$DEST"
cp -r "$ENV_DB"/. "$DEST"/
rm -rf "$ENV_DB"
ln -s "$DEST" "$ENV_DB"
echo "Prokka database ready at databases/prokka/ and linked to environment"
