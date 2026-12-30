#!/usr/bin/env bash
# Runs once when a GitHub Codespace is created.
# Prepares only what the first annotation needs: the genome downloader and Prokka.
set -euo pipefail

curl -fsSL https://pixi.sh/install.sh | bash
export PATH="$HOME/.pixi/bin:$PATH"

pixi install -e env-datasets
pixi install -e env-prokka
pixi run -e env-prokka download-prokka-db

# Remove saved installation files. A codespace has a small disk.
pixi clean cache --conda --yes || true

echo
echo "Ready. Open a new terminal, then follow 'Start here' in README.md"
