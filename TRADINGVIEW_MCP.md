# TradingView MCP — Panduan Setup

Integrasi [tradingview-mcp](https://github.com/tradesdontlie/tradingview-mcp) supaya Claude Code bisa menganalisa chart TradingView kamu: membaca harga & indikator, mengganti simbol/timeframe, menggambar di chart, mengelola alert, dan mengembangkan Pine Script.

## Cara Kerja

Server MCP ini **bukan** koneksi ke server TradingView. Ia mengendalikan aplikasi **TradingView Desktop yang berjalan di komputermu** lewat Chrome DevTools Protocol (CDP) di port 9222. Karena itu:

- Wajib ada **aplikasi TradingView Desktop** terpasang (langganan berbayar untuk data real-time).
- Analisa hanya bisa dilakukan **di mesin lokal** tempat TradingView berjalan — tidak bisa dari sesi cloud/remote.
- Tidak ada data yang dikirim keluar; semua proses lokal.

## Prasyarat

- TradingView Desktop app
- Node.js 18+
- Claude Code

## Langkah Setup

```bash
# 1. Dari root repo sakura-tools, install server MCP-nya
./scripts/setup_tradingview_mcp.sh

# 2. Jalankan TradingView Desktop dengan debug port aktif
#    (pilih sesuai OS)
tools/tradingview-mcp/scripts/launch_tv_debug_linux.sh    # Linux
tools/tradingview-mcp/scripts/launch_tv_debug_mac.sh      # macOS
tools\tradingview-mcp\scripts\launch_tv_debug.bat         # Windows

# 3. Verifikasi koneksi
node tools/tradingview-mcp/src/cli/index.js status
```

Kalau `status` mengembalikan `"success": true`, buka Claude Code di repo ini. File `.mcp.json` sudah mendaftarkan server `tradingview`, jadi tools-nya (`tv_*`) langsung tersedia.

## Contoh Perintah Analisa ke Claude

- "Cek harga BTCUSDT sekarang dan analisa RSI + MACD di timeframe 4 jam"
- "Ganti chart ke IDX:BBCA timeframe daily, lalu screenshot dan analisa trennya"
- "Ambil 200 bar OHLCV terakhir dan cari level support/resistance"
- "Buatkan indikator Pine Script untuk deteksi divergence RSI, compile, dan pasang di chart"
- "Pasang alert kalau harga tembus 65000"

## CLI Tanpa Claude

Semua tool juga tersedia sebagai CLI `tv`:

```bash
cd tools/tradingview-mcp
node src/cli/index.js quote            # harga real-time
node src/cli/index.js ohlcv --bars 100 # data OHLCV
node src/cli/index.js values           # nilai indikator aktif
node src/cli/index.js screenshot       # tangkap chart
```

## Catatan Sesi Remote (Claude Code Web)

Di environment remote, analisa live tidak bisa berjalan karena (1) tidak ada TradingView Desktop, dan (2) kebijakan jaringan memblokir tradingview.com. Yang tetap berfungsi offline: analisa statis Pine Script (`tv pine analyze`) dan seluruh unit test non-jaringan (147/152 lulus saat diverifikasi).
