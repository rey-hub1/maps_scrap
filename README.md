# Maps Scraper

Alat lokal untuk mencari tempat berdasarkan kata kunci dan lokasi, melihat hasil di halaman web, dan menyimpan hasilnya dalam CSV. Flask menyediakan antarmuka dan status pencarian. Playwright membuka halaman sumber, lalu skrip Python merapikan data yang ditemukan.

## Menjalankan

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Flask playwright
python -m playwright install chromium
python app.py
```

Buka [localhost:5000](http://127.0.0.1:5000), isi kata kunci, lokasi, dan batas hasil. Tunggu pencarian selesai sebelum mengunduh CSV. Hasil bergantung pada ketersediaan halaman dan struktur tampilan sumber.

Gunakan antarmuka ini di komputer lokal. Server Flask dijalankan dalam mode debug. Periksa aturan sumber dan hindari mengumpulkan data yang tidak diperlukan.

## Struktur

- `app.py` menjalankan antarmuka Flask dan melaporkan progres.
- `scraper.py` mencari tempat dan menyusun CSV.
- `templates/index.html` menampilkan form dan hasil.

## Lisensi

Kode asli tersedia dengan [lisensi MIT](LICENSE). Data hasil pencarian, tangkapan layar, dan konten penyedia pihak ketiga mengikuti hak dan ketentuan sumber masing-masing.
