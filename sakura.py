#!/usr/bin/env python3
import dns.resolver
from concurrent.futures import ThreadPoolExecutor
import sys

print("="*60)
print("     SAKURA DOMAIN FINDER + IP CONVERTER")
print("="*60)
print()

# Daftar domain yang akan dicari
domains = []

# 1. Pola www1 sampai www200
for i in range(1, 201):
    domains.append(f"www{i}.sakura.ne.jp")

# 2. Pola umum
umum = ['www', 'blog', 'mail', 'web', 'test', 'dev', 'admin', 'server', 'user', 'home']
for d in umum:
    domains.append(f"{d}.sakura.ne.jp")

# 3. Pola huruf a-z
for huruf in 'abcdefghijklmnopqrstuvwxyz':
    domains.append(f"{huruf}.sakura.ne.jp")

print(f"[*] Total domain target: {len(domains)}")
print("[*] Mulai scanning...\n")

aktif = 0

def cek(domain):
    global aktif
    try:
        hasil = dns.resolver.resolve(domain, 'A', lifetime=3)
        for ip in hasil:
            aktif += 1
            print(f"[LIVE #{aktif}] {domain} -> {ip}")
    except:
        pass

# Jalankan dengan 20 thread (cepat)
with ThreadPoolExecutor(max_workers=20) as executor:
    executor.map(cek, domains)

print("\n" + "="*60)
print(f"[✓] SELESAI! Ditemukan {aktif} domain aktif")
print("="*60)
