#!/usr/bin/env python3
"""
HAPUS VOKAL LAKI-LAKI  -  Male Vocal Remover for any video
===========================================================

Menghapus / menekan vokal (khususnya suara pria) dari file video apa pun,
lalu menyimpan ulang videonya dengan audio yang sudah diproses.

Catatan jujur soal keterbatasan:
  Tidak ada teknik yang bisa 100% mengenali "gender" penyanyi/pembicara lalu
  menghapus HANYA suara pria. Tool ini memakai pendekatan praktis terbaik:
    - Pemisahan stem AI (Demucs) untuk memisahkan vokal dari musik.
    - Penekanan frekuensi fundamental rendah (khas suara pria, ~80-200 Hz)
      sambil mempertahankan komponen vokal frekuensi lebih tinggi (cenderung wanita).
  Hasil akan bagus untuk banyak lagu/klip, tapi bisa tidak sempurna kalau suara
  pria & wanita tumpang tindih pada frekuensi & posisi stereo yang sama.

Butuh: ffmpeg + ffprobe (wajib).  Opsional: demucs (untuk mode 'demucs').

Contoh pakai:
    python3 hapus_vokal_lk.py input.mp4
    python3 hapus_vokal_lk.py input.mkv -o hasil.mp4 --mode demucs
    python3 hapus_vokal_lk.py klip.mov --mode karaoke
    python3 hapus_vokal_lk.py lagu.mp4 --mode male --low 80 --high 220
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile


# ---------------------------------------------------------------- utilities
def cetak_judul():
    print("=" * 60)
    print("        HAPUS VOKAL LAKI-LAKI  (Male Vocal Remover)")
    print("=" * 60)
    print()


def butuh_biner(nama):
    """Pastikan sebuah program tersedia di PATH."""
    path = shutil.which(nama)
    if not path:
        print(f"[X] '{nama}' tidak ditemukan.")
        if nama in ("ffmpeg", "ffprobe"):
            print("    Pasang ffmpeg dulu:")
            print("      - Ubuntu/Debian : sudo apt install ffmpeg")
            print("      - macOS (brew)  : brew install ffmpeg")
            print("      - Windows       : https://ffmpeg.org/download.html")
        elif nama == "demucs":
            print("    Pasang demucs:  pip install demucs")
        sys.exit(1)
    return path


def jalankan(cmd, tenang=False):
    """Jalankan perintah, hentikan program kalau gagal."""
    if not tenang:
        print(f"    $ {' '.join(cmd)}")
    hasil = subprocess.run(
        cmd,
        stdout=(subprocess.DEVNULL if tenang else None),
        stderr=(subprocess.PIPE if tenang else None),
    )
    if hasil.returncode != 0:
        if tenang and hasil.stderr:
            sys.stderr.write(hasil.stderr.decode(errors="replace"))
        print(f"[X] Perintah gagal (kode {hasil.returncode}).")
        sys.exit(hasil.returncode)


def info_audio(ffprobe, video):
    """Ambil jumlah channel audio & sample rate dari file."""
    cmd = [
        ffprobe, "-v", "error",
        "-select_streams", "a:0",
        "-show_entries", "stream=channels,sample_rate",
        "-of", "json", video,
    ]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0 or not out.stdout.strip():
        print("[X] Tidak menemukan trek audio pada file ini.")
        sys.exit(1)
    data = json.loads(out.stdout)
    stream = (data.get("streams") or [{}])[0]
    channels = int(stream.get("channels", 0) or 0)
    if channels == 0:
        print("[X] File tidak punya channel audio.")
        sys.exit(1)
    sample_rate = int(stream.get("sample_rate", 44100) or 44100)
    return channels, sample_rate


# ---------------------------------------------------------------- filter graphs
def filter_karaoke(channels):
    """
    Pembatalan center-channel: menghapus apa pun yang di-pan di tengah
    (mayoritas vokal). Butuh stereo; kalau mono, tidak bisa center-cancel.
    """
    if channels < 2:
        print("[!] Audio mono - center-cancel tidak berlaku, pakai band-reject saja.")
        return filter_male(channels, 80, 200)
    # c0 = L - R, c1 = R - L  -> konten tengah saling meniadakan.
    return "pan=stereo|c0=c0-c1|c1=c1-c0"


def filter_male(channels, low, high):
    """
    Target rentang fundamental suara pria dengan band-reject tajam, lalu
    tambah center-cancel (kalau stereo) supaya bodi vokal ikut tertekan.
    Frekuensi tinggi (tempat banyak vokal wanita) dibiarkan.
    """
    tengah = int((low * high) ** 0.5)          # tengah geometrik band
    lebar = max(high - low, 1)
    # dua band-reject bertumpuk supaya penekanan lebih dalam
    chain = (
        f"equalizer=f={tengah}:width_type=h:width={lebar}:g=-18,"
        f"equalizer=f={tengah}:width_type=h:width={lebar}:g=-14"
    )
    if channels >= 2:
        chain = "pan=stereo|c0=0.6*c0-0.4*c1|c1=0.6*c1-0.4*c0," + chain
    return chain


# ---------------------------------------------------------------- demucs mode
def proses_demucs(ffmpeg, ffprobe, video, keluaran, low, high, sample_rate):
    """
    Pisahkan vokal dari musik pakai Demucs, lalu bangun ulang audio:
    instrumental penuh + vokal yang fundamental rendahnya (suara pria) ditekan.
    """
    demucs = butuh_biner("demucs")
    with tempfile.TemporaryDirectory() as tmp:
        wav_asli = os.path.join(tmp, "audio.wav")
        print("[1/4] Mengekstrak audio dari video...")
        jalankan([ffmpeg, "-y", "-i", video, "-vn",
                  "-ar", str(sample_rate), "-ac", "2", wav_asli], tenang=True)

        print("[2/4] Memisahkan vokal & musik dengan Demucs (butuh waktu)...")
        jalankan([demucs, "--two-stems", "vocals", "-o", tmp, wav_asli], tenang=True)

        # Demucs menaruh hasil di tmp/<model>/audio/{vocals,no_vocals}.wav
        vokal = instrumen = None
        for akar, _, berkas in os.walk(tmp):
            for b in berkas:
                if b == "vocals.wav":
                    vokal = os.path.join(akar, b)
                elif b == "no_vocals.wav":
                    instrumen = os.path.join(akar, b)
        if not vokal or not instrumen:
            print("[X] Output Demucs tidak ditemukan.")
            sys.exit(1)

        print("[3/4] Menekan komponen suara pria pada trek vokal...")
        # Buang fundamental rendah dari stem vokal (paling khas suara pria),
        # lalu campur kembali dengan instrumental.
        campur = os.path.join(tmp, "final.wav")
        filter_kompleks = (
            f"[0:a]highpass=f={high}:poles=2,"
            f"equalizer=f={int((low*high)**0.5)}:width_type=h:width={high-low}:g=-20"
            f"[vk];"
            f"[vk][1:a]amix=inputs=2:duration=longest:normalize=0[out]"
        )
        jalankan([ffmpeg, "-y", "-i", vokal, "-i", instrumen,
                  "-filter_complex", filter_kompleks, "-map", "[out]",
                  campur], tenang=True)

        print("[4/4] Menggabungkan audio bersih ke video...")
        gabung_ke_video(ffmpeg, video, campur, keluaran)


# ---------------------------------------------------------------- muxing
def gabung_ke_video(ffmpeg, video_asli, audio_baru, keluaran):
    """Salin stream video apa adanya, ganti audionya dengan audio_baru."""
    jalankan([ffmpeg, "-y", "-i", video_asli, "-i", audio_baru,
              "-map", "0:v:0", "-map", "1:a:0",
              "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
              "-shortest", keluaran], tenang=True)


def proses_ffmpeg(ffmpeg, video, keluaran, filtergraph):
    """Proses langsung dengan satu filtergraph audio, video di-copy."""
    print("[*] Memproses audio & menyimpan video...")
    jalankan([ffmpeg, "-y", "-i", video,
              "-af", filtergraph,
              "-map", "0:v?", "-map", "0:a",
              "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
              keluaran], tenang=True)


# ---------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(
        description="Hapus / tekan vokal laki-laki dari video apa pun.")
    p.add_argument("input", help="File video sumber (mp4/mkv/mov/webm/avi/...)")
    p.add_argument("-o", "--output", help="File video hasil (default: <nama>_no_male.mp4)")
    p.add_argument("--mode", choices=["demucs", "male", "karaoke"], default="demucs",
                   help="demucs = paling akurat (butuh demucs); "
                        "male = filter frekuensi suara pria; "
                        "karaoke = hapus semua vokal center (default: demucs)")
    p.add_argument("--low", type=int, default=80,
                   help="Batas bawah frekuensi fundamental pria dalam Hz (default 80)")
    p.add_argument("--high", type=int, default=200,
                   help="Batas atas frekuensi fundamental pria dalam Hz (default 200)")
    args = p.parse_args()

    cetak_judul()

    if not os.path.isfile(args.input):
        print(f"[X] File tidak ditemukan: {args.input}")
        sys.exit(1)

    ffmpeg = butuh_biner("ffmpeg")
    ffprobe = butuh_biner("ffprobe")

    keluaran = args.output
    if not keluaran:
        akar, _ = os.path.splitext(args.input)
        keluaran = f"{akar}_no_male.mp4"

    channels, sample_rate = info_audio(ffprobe, args.input)
    print(f"[*] Input   : {args.input}")
    print(f"[*] Output  : {keluaran}")
    print(f"[*] Mode    : {args.mode}")
    print(f"[*] Audio   : {channels} channel, {sample_rate} Hz")
    print()

    if args.mode == "demucs":
        if not shutil.which("demucs"):
            print("[!] 'demucs' belum terpasang. Beralih ke mode 'male'.")
            print("    Untuk hasil terbaik: pip install demucs\n")
            proses_ffmpeg(ffmpeg, args.input, keluaran,
                          filter_male(channels, args.low, args.high))
        else:
            proses_demucs(ffmpeg, ffprobe, args.input, keluaran,
                          args.low, args.high, sample_rate)
    elif args.mode == "karaoke":
        proses_ffmpeg(ffmpeg, args.input, keluaran, filter_karaoke(channels))
    else:  # male
        proses_ffmpeg(ffmpeg, args.input, keluaran,
                      filter_male(channels, args.low, args.high))

    print()
    print("=" * 60)
    print(f"[✓] SELESAI! Video hasil: {keluaran}")
    print("=" * 60)


if __name__ == "__main__":
    main()
