from playwright.sync_api import sync_playwright
import time
import csv

def tangani_consent(page):
    selectors = [
        'button[aria-label*="Accept all"]',
        'button[aria-label*="Setujui semua"]',
        'button[aria-label*="Agree"]',
        'form[action*="consent"] button',
        'button:has-text("Accept all")',
        'button:has-text("Setujui semua")',
        'button:has-text("I agree")',
    ]
    for sel in selectors:
        try:
            btn = page.locator(sel).first
            btn.wait_for(timeout=3000)
            btn.click()
            print(f"Dialog consent ditutup dengan selector: {sel}")
            time.sleep(1)
            return
        except Exception:
            continue

def ambil_teks(page, selectors):
    """Coba beberapa selector, kembalikan teks pertama yang ditemukan."""
    for sel in selectors:
        try:
            el = page.locator(sel).first
            el.wait_for(timeout=2000)
            teks = el.inner_text().strip()
            if teks:
                return teks
        except Exception:
            continue
    return ""

def ambil_detail(page):
    """Ambil detail lengkap dari panel samping yang sudah terbuka."""
    detail = {}

    # Nama
    detail["nama"] = ambil_teks(page, [
        'h1.DUwDvf',
        'h1[class*="fontHeadlineLarge"]',
        'h1',
    ])

    # Rating
    detail["rating"] = ambil_teks(page, [
        'div.F7nice span[aria-hidden="true"]',
        'span.ceNzKf',
        'span[role="img"][aria-label*="bintang"]',
        'div.F7nice',
    ])

    # Jumlah ulasan
    detail["jumlah_ulasan"] = ambil_teks(page, [
        'div.F7nice span[aria-label*="ulasan"]',
        'span[aria-label*="reviews"]',
        'button[jsaction*="pane.rating"] span',
    ])
    # Bersihkan tanda kurung
    detail["jumlah_ulasan"] = detail["jumlah_ulasan"].strip("()")

    # Kategori
    detail["kategori"] = ambil_teks(page, [
        'button.DkEaL',
        'span.mgr77e button',
        'button[jsaction*="category"]',
    ])

    # Alamat
    detail["alamat"] = ambil_teks(page, [
        'button[data-item-id="address"] div.Io6YTe',
        'button[aria-label*="Alamat"] div.Io6YTe',
        'button[aria-label*="Address"] div.Io6YTe',
        '[data-tooltip="Salin alamat"] div.Io6YTe',
    ])

    # Nomor telepon
    detail["telepon"] = ambil_teks(page, [
        'button[data-item-id*="phone"] div.Io6YTe',
        'button[aria-label*="Telepon"] div.Io6YTe',
        'button[aria-label*="Phone"] div.Io6YTe',
    ])

    # Website
    detail["website"] = ambil_teks(page, [
        'a[data-item-id="authority"] div.Io6YTe',
        'a[aria-label*="Website"] div.Io6YTe',
        'a[href*="http"][data-item-id="authority"]',
    ])

    # Jam buka (status sekarang)
    detail["jam_buka"] = ambil_teks(page, [
        'div[data-hide-tooltip-on-mouse-move] span',
        'span.ZDu9vd span',
        'button[data-item-id="oh"] div.Io6YTe',
        'div.o0Svhf span',
    ])

    # URL Google Maps
    detail["url_maps"] = page.url

    return detail

def cari_cafe():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        url = "https://www.google.com/maps/search/Cafe+di+Purwakarta"
        print(f"Membuka: {url}")
        page.goto(url, wait_until="domcontentloaded")

        tangani_consent(page)

        print("Menunggu hasil pencarian...")
        try:
            page.wait_for_selector('a[href*="/maps/place/"]', timeout=30000)
        except Exception:
            print("Timeout menunggu hasil pencarian.")
            browser.close()
            return

        time.sleep(2)

        # Ambil semua link tempat yang ada di daftar
        place_links = page.locator('a[href*="/maps/place/"]').all()
        hrefs = []
        for link in place_links:
            href = link.get_attribute('href')
            nama = link.get_attribute('aria-label')
            if href and nama and href not in hrefs:
                hrefs.append(href)

        print(f"Ditemukan {len(hrefs)} tempat. Mengambil detail...\n")

        hasil = []
        for i, href in enumerate(hrefs[:10], 1):
            print(f"[{i}/{min(len(hrefs), 10)}] Membuka detail...")
            try:
                page.goto(href, wait_until="domcontentloaded")
                time.sleep(2)
                detail = ambil_detail(page)
                hasil.append(detail)
                print(f"    Nama     : {detail['nama']}")
                print(f"    Rating   : {detail['rating']} ({detail['jumlah_ulasan']} ulasan)")
                print(f"    Alamat   : {detail['alamat']}")
                print(f"    Telepon  : {detail['telepon']}")
                print(f"    Website  : {detail['website']}")
                print(f"    Jam buka : {detail['jam_buka']}")
                print()
            except Exception as e:
                print(f"    Gagal mengambil detail: {e}\n")
                continue

        # Simpan ke CSV
        nama_file = "cafe_purwakarta.csv"
        kolom = ["nama", "rating", "jumlah_ulasan", "kategori", "alamat", "telepon", "website", "jam_buka", "url_maps"]
        with open(nama_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=kolom)
            writer.writeheader()
            writer.writerows(hasil)

        print(f"=== Selesai! Data disimpan ke '{nama_file}' ({len(hasil)} baris) ===")
        browser.close()

if __name__ == "__main__":
    cari_cafe()
