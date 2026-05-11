#!/bin/bash
set -euo pipefail

DEFAULT_DIR="$HOME/.local/bin"
BIN_DIR="${PREFIX:-$DEFAULT_DIR}"
ROOT="$(cd "$(dirname "$0")" && pwd)"
SOURCE="$ROOT/bin/u60p-cli"
PYTHON="${PYTHON:-python3}"

echo "==> Installing u60p-cli to $BIN_DIR"

# Install Python dependencies
if [ -n "${VIRTUAL_ENV:-}" ]; then
  "$PYTHON" -m pip install -r "$ROOT/requirements.txt"
else
  "$PYTHON" -m pip install --user -r "$ROOT/requirements.txt"
fi

# Copy executable
mkdir -p "$BIN_DIR"
cp "$SOURCE" "$BIN_DIR/u60p-cli"
chmod +x "$BIN_DIR/u60p-cli"

echo "==> Done. Run 'u60p-cli --help' to verify."
echo "==> If needed, add '$BIN_DIR' to your PATH."
