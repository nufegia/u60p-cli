#!/bin/bash
set -e

DEFAULT_PREFIX="/usr/local"
BIN_DIR="${PREFIX:-$DEFAULT_PREFIX}/bin"
SOURCE="$(cd "$(dirname "$0")" && pwd)/bin/u60p-cli"

echo "==> Installing u60p-cli to $BIN_DIR"

# Install Python dependencies
pip3 install click httpx rich

# Copy executable
mkdir -p "$BIN_DIR"
cp "$SOURCE" "$BIN_DIR/u60p-cli"
chmod +x "$BIN_DIR/u60p-cli"

echo "==> Done. Run 'u60p-cli --help' to verify."
