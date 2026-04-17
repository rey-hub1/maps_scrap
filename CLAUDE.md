# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Tentang Proyek

Scraper sederhana berbasis **Playwright** untuk mengambil data tempat (cafe, dll.) dari Google Maps. Script membuka browser Chrome secara visible (non-headless), mencari lokasi di Google Maps, lalu mengekstrak nama tempat dari hasil pencarian.

## Perintah yang Digunakan

### Menjalankan scraper

```bash
python srap.py
```

### Instalasi dependensi

```bash
pip install playwright
playwright install chromium
```

## Arsitektur

Satu file utama: `srap.py`

- Fungsi `cari_cafe()` menggunakan `sync_playwright` untuk mengotomasi browser
- Alur kerja: buka Google Maps → isi form pencarian → tunggu hasil → ekstrak `aria-label` dari semua elemen `a[href*="/maps/place/"]`
- Saat ini menggunakan `time.sleep(5)` sebagai jeda; bisa diganti dengan Playwright `wait_for_selector` untuk lebih andal
- `headless=False` diset secara sengaja agar proses browser dapat diamati secara visual

## Catatan Pengembangan

- Google Maps memiliki rate limiting dan perlindungan bot — jangan jalankan terlalu sering
- Selector CSS (`input#searchboxinput`, `a[href*="/maps/place/"]`) dapat berubah jika Google mengupdate UI-nya
- Saat ini hanya mengambil 10 hasil teratas (`places[:10]`)
