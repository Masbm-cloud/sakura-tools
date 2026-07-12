#!/bin/bash
# Setup TradingView MCP server untuk sakura-tools.
# Meng-clone tradingview-mcp ke tools/ dan meng-install dependensinya.
# Jalankan dari root repo: ./scripts/setup_tradingview_mcp.sh
set -euo pipefail

REPO_URL="https://github.com/tradesdontlie/tradingview-mcp.git"
DEST="$(cd "$(dirname "$0")/.." && pwd)/tools/tradingview-mcp"

if ! command -v node >/dev/null 2>&1; then
  echo "Error: Node.js 18+ dibutuhkan tapi tidak ditemukan." >&2
  exit 1
fi

if [ -d "$DEST/.git" ]; then
  echo "tradingview-mcp sudah ada, menarik update..."
  git -C "$DEST" pull --ff-only
else
  mkdir -p "$(dirname "$DEST")"
  git clone "$REPO_URL" "$DEST"
fi

echo "Meng-install dependensi..."
npm install --prefix "$DEST"

echo ""
echo "Selesai. Langkah berikutnya:"
echo "1. Jalankan TradingView Desktop dengan debug port:"
echo "   Linux  : $DEST/scripts/launch_tv_debug_linux.sh"
echo "   macOS  : $DEST/scripts/launch_tv_debug_mac.sh"
echo "   Windows: $DEST\\scripts\\launch_tv_debug.bat"
echo "2. Cek koneksi: node $DEST/src/cli/index.js status"
echo "3. Buka Claude Code di repo ini — server MCP 'tradingview' dari .mcp.json akan aktif."
