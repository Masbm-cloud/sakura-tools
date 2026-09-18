# Hapus Vokal Laki-Laki (Male Vocal Remover)

Tool untuk menghapus / menekan vokal (khususnya suara pria) dari **video apa pun**
(mp4, mkv, mov, webm, avi, ...), lalu menyimpan ulang videonya dengan audio yang
sudah diproses. Stream video **disalin apa adanya** (tidak di-encode ulang), jadi
kualitas gambar tidak berubah.

## Kejujuran soal hasil

Tidak ada software yang bisa 100% mengenali gender penyanyi/pembicara lalu
menghapus **hanya** suara pria. Tool ini memakai pendekatan praktis terbaik dan
hasilnya akan bagus untuk banyak lagu/klip, tapi bisa tidak sempurna kalau suara
pria & wanita tumpang tindih di frekuensi dan posisi stereo yang sama.

## Kebutuhan

- **ffmpeg + ffprobe** (wajib)
  - Ubuntu/Debian: `sudo apt install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Windows: https://ffmpeg.org/download.html
- **demucs** (opsional, untuk hasil terbaik): `pip install demucs`

## Cara pakai

```bash
# Default: mode demucs (kalau demucs tidak ada, otomatis pindah ke mode 'male')
python3 hapus_vokal_lk.py input.mp4

# Tentukan nama output
python3 hapus_vokal_lk.py input.mkv -o hasil.mp4

# Paksa pakai AI stem separation (paling akurat)
python3 hapus_vokal_lk.py input.mp4 --mode demucs

# Mode filter frekuensi suara pria (tanpa AI, cepat)
python3 hapus_vokal_lk.py lagu.mp4 --mode male --low 80 --high 220

# Mode karaoke: hapus semua vokal yang di-pan tengah (pria & wanita)
python3 hapus_vokal_lk.py klip.mov --mode karaoke
```

## Mode

| Mode      | Cara kerja                                                                 | Butuh demucs |
|-----------|----------------------------------------------------------------------------|:------------:|
| `demucs`  | Pisahkan vokal dari musik pakai AI, lalu tekan fundamental rendah (pria).   | Ya           |
| `male`    | Band-reject frekuensi fundamental pria (~80-200 Hz) + center-cancel.        | Tidak        |
| `karaoke` | Pembatalan center-channel — menghapus semua vokal center (pria & wanita).   | Tidak        |

## Opsi

- `--low` / `--high` : rentang frekuensi fundamental suara pria dalam Hz
  (default 80-200). Naikkan `--high` kalau suara pria masih terdengar; turunkan
  kalau musik/vokal wanita ikut hilang.
