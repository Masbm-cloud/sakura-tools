# IFVG NAS100 — Indikator TradingView

Indikator Pine Script v6 untuk setup **Inverse Fair Value Gap (IFVG)** yang disetel khusus untuk NASDAQ 100 (NAS100, US100, USTEC, NQ, MNQ). File: [`ifvg_nas100.pine`](ifvg_nas100.pine).

## Cara pasang

1. Buka TradingView, lalu buka chart NAS100 dari broker/prop firm kamu (mis. `PEPPERSTONE:NAS100`, `OANDA:NAS100USD`, `CAPITALCOM:US100`, atau `CME_MINI:NQ1!`).
2. Pilih timeframe **M1 atau M5**.
3. Buka **Pine Editor**, hapus isinya, lalu tempel seluruh isi `ifvg_nas100.pine`.
4. Klik **Save**, lalu **Add to chart**.
5. Di **Settings → Risiko & lot**, isi *Nilai $ per poin per 1 lot* sesuai spesifikasi kontrak broker kamu (lihat bagian Lot di bawah).

## Cara kerjanya

1. **FVG**: gap tiga candle (low candle 3 > high candle 1, atau kebalikannya) yang lolos filter ukuran. Ditandai kotak abu-abu putus-putus.
2. **Inversi**: kalau ada candle yang **close** menembus FVG ke sisi sebaliknya, kotaknya berubah warna dan diberi tulisan "IFVG".
   - FVG bullish yang jebol ke bawah → IFVG **merah** (jadi resisten, cari SELL)
   - FVG bearish yang jebol ke atas → IFVG **hijau** (jadi support, cari BUY)
3. **Sinyal** (mode default *Retest*): harga kembali menyentuh IFVG lalu candle close di luar zona searah sinyal. Label menampilkan Entry, SL, TP, dan lot.
4. IFVG yang ditembus balik oleh close (zona gagal) diberi garis putus-putus dan tidak dipakai lagi.

Semua perhitungan jalan di candle yang sudah close, jadi sinyal yang sudah muncul tidak hilang (tidak repaint).

## Apa yang beda di versi NAS100

| Hal | Versi NAS100 |
|---|---|
| Satuan | **Poin** (1 poin = 1,0 harga), bukan pip |
| Filter gap | Minimal 4 poin **dan** 0,3 × ATR (dipakai yang lebih besar), supaya gap kecil saat pasar sepi tidak ikut |
| Jeda pasar | Gap di jeda harian 17.00–18.00 NY dan weekend **dibuang**, karena itu gap buka pasar, bukan displacement |
| Sesi | Default hanya **NY AM 09.30–11.00 NY**. Jam sesi dihitung di zona waktu New York, jadi pergeseran DST AS otomatis |
| SL | Di luar ujung IFVG / ekor candle + buffer 5 poin (sudah termasuk spread). Sinyal dengan SL > 60 poin dilewati |
| Lot | Dihitung dari risiko $ dan nilai $ per poin kontrak NAS100 |
| Kuota | Maksimal 3 sinyal per hari (aturan disiplin untuk prop firm) |

### Jam sesi dalam WIB

| Sesi | Jam New York | WIB saat DST AS (Mar–Nov) | WIB di luar DST |
|---|---|---|---|
| London | 03.00 – 05.00 | 14.00 – 16.00 | 15.00 – 17.00 |
| **NY AM** (default) | 09.30 – 11.00 | **20.30 – 22.00** | **21.30 – 23.00** |
| NY PM | 13.30 – 16.00 | 00.30 – 03.00 | 01.30 – 04.00 |

Data ekonomi AS (CPI, NFP) rilis jam 08.30 NY (19.30 WIB saat DST), yaitu satu jam sebelum NY AM dibuka. Jangan pasang order pending yang masih menggantung di jam itu.

## Lot

```
lot = risiko $ ÷ (jarak SL dalam poin × nilai $ per poin per lot)
```

Contoh: risiko $100, SL 25 poin, broker CFD $1/poin/lot → 100 ÷ (25 × 1) = **4,00 lot**.

Nilai $ per poin **berbeda-beda antar broker**, jadi cek spesifikasi kontraknya dulu:

| Instrumen | $ per poin per lot/kontrak |
|---|---|
| CFD NAS100 (kebanyakan broker & prop firm) | 1 (ada yang 10 atau 20) |
| Futures NQ | 20 |
| Futures MNQ | 2 |

## Parameter penting

| Parameter | Default | Kapan diubah |
|---|---|---|
| Mode entry | Retest | *Inversi* untuk entry lebih cepat, tapi SL-nya lebih lebar |
| Gap minimum (poin) | 4 | Naikkan ke 8–15 di M5, lebih tinggi lagi di M15 |
| Buffer SL (poin) | 5 | Naikkan kalau spread broker lebar atau sering kena SL tipis |
| SL maksimum (poin) | 60 | Sesuaikan dengan batas risiko per trade kamu |
| Risk : Reward | 2 | — |
| Batas waktu retest | 30 bar | IFVG yang tidak di-retest dianggap basi |
| Maks sinyal per hari | 3 | 0 = tanpa batas |

Parameter default disetel untuk M1–M5. Di timeframe lebih tinggi, naikkan gap minimum, buffer SL, dan SL maksimum.

## Alert

Buat alert di chart, lalu pilih indikator **IFVG NAS100** dengan salah satu kondisi:

- **Any alert() function call**: pesan lengkap dengan Entry, SL, dan TP
- **IFVG BUY** / **IFVG SELL**: hanya satu arah

## Tabel statistik

Pojok kanan atas menampilkan jumlah sinyal, menang/kalah, winrate, dan net R dari data yang sedang dimuat di chart. Kalau SL dan TP tersentuh di candle yang sama, trade dihitung **kalah**, jadi hasilnya cenderung konservatif. Tabel ini untuk membandingkan setting dengan cepat, bukan pengganti backtest yang sebenarnya.

---

*Materi edukasi, bukan saran finansial. Backtest dulu minimal 100 sinyal di akun demo sebelum dipakai di challenge prop firm mana pun.*
