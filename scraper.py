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
            time.sleep(1)
            return
        except Exception:
            continue

def ambil_teks(page, selectors):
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
    detail = {}
    detail["nama"] = ambil_teks(page, ['h1.DUwDvf', 'h1[class*="fontHeadlineLarge"]', 'h1'])
    detail["rating"] = ambil_teks(page, ['div.F7nice span[aria-hidden="true"]', 'span.ceNzKf'])
    detail["jumlah_ulasan"] = ambil_teks(page, [
        'div.F7nice span[aria-label*="ulasan"]',
        'span[aria-label*="reviews"]',
    ]).strip("()")
    detail["kategori"] = ambil_teks(page, ['button.DkEaL', 'span.mgr77e button'])
    detail["alamat"] = ambil_teks(page, [
        'button[data-item-id="address"] div.Io6YTe',
        'button[aria-label*="Alamat"] div.Io6YTe',
        'button[aria-label*="Address"] div.Io6YTe',
    ])
    detail["telepon"] = ambil_teks(page, [
        'button[data-item-id*="phone"] div.Io6YTe',
        'button[aria-label*="Telepon"] div.Io6YTe',
        'button[aria-label*="Phone"] div.Io6YTe',
    ])
    detail["website"] = ambil_teks(page, [
        'a[data-item-id="authority"] div.Io6YTe',
        'a[aria-label*="Website"] div.Io6YTe',
    ])
    detail["jam_buka"] = ambil_teks(page, [
        'div[data-hide-tooltip-on-mouse-move] span',
        'span.ZDu9vd span',
        'button[data-item-id="oh"] div.Io6YTe',
    ])
    detail["url_maps"] = page.url
    return detail

def jalankan_scraper(keyword, lokasi, max_results, progress_cb=None):
    def log(msg, data=None):
        if progress_cb:
            progress_cb(msg, data)

    hasil = []
    query = f"{keyword} di {lokasi}".replace(" ", "+")
    url = f"https://www.google.com/maps/search/{query}"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        log("Membuka Google Maps...")
        page.goto(url, wait_until="domcontentloaded")
        tangani_consent(page)

        log("Menunggu hasil pencarian...")
        try:
            page.wait_for_selector('a[href*="/maps/place/"]', timeout=30000)
        except Exception:
            log("ERROR: Timeout menunggu hasil pencarian.")
            browser.close()
            return []

        time.sleep(2)

        # Scroll panel hasil sampai terkumpul cukup link atau tidak ada tambahan baru
        log("Mengumpulkan daftar tempat (scroll)...")
        panel_selector = 'div[role="feed"]'
        hrefs = []

        for _ in range(15):  # maksimal 15x scroll
            place_links = page.locator('a[href*="/maps/place/"]').all()
            for link in place_links:
                href = link.get_attribute('href')
                nama = link.get_attribute('aria-label')
                if href and nama and href not in hrefs:
                    hrefs.append(href)

            if len(hrefs) >= max_results:
                break

            # Scroll panel kiri ke bawah
            try:
                panel = page.locator(panel_selector).first
                panel.evaluate("el => el.scrollBy(0, 600)")
                time.sleep(1.2)
            except Exception:
                break

        total = min(len(hrefs), max_results)
        log(f"Ditemukan {len(hrefs)} tempat, mengambil {total} detail...")

        for i, href in enumerate(hrefs[:max_results], 1):
            log(f"[{i}/{total}] Mengambil detail...")
            try:
                page.goto(href, wait_until="domcontentloaded")
                time.sleep(2)
                detail = ambil_detail(page)
                hasil.append(detail)
                log(f"OK: {detail['nama']}", detail)
            except Exception as e:
                log(f"Gagal: {e}")

        browser.close()

    # Simpan CSV
    nama_file = f"{keyword}_{lokasi}.csv".replace(" ", "_")
    kolom = ["nama", "rating", "jumlah_ulasan", "kategori", "alamat", "telepon", "website", "jam_buka", "url_maps"]
    with open(nama_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=kolom)
        writer.writeheader()
        writer.writerows(hasil)

    log(f"SELESAI:{nama_file}")
    return hasil
