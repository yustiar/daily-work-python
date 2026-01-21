# -*- coding: utf-8 -*-
import requests
import time
import random
import urllib3
import re
import sys

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- KONFIGURASI ---
URL = 'https://matchapro.web.bps.go.id/direktori-usaha/data-gc-card'
URL_KONFIRMASI = "https://matchapro.web.bps.go.id/dirgc/konfirmasi-user"
URL_UTAMA = "https://matchapro.web.bps.go.id/dirgc"

TOKEN_BPS = 'ezyv714QBxyx0XmGIhsRjyP1OYVRGKlnXHPQCmwx'

session = requests.Session()

headers = {
    'Accept': '*/*',
    'Accept-Language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
    'X-Requested-With': 'XMLHttpRequest',
    'Sec-CH-UA': 'Android WebView',
    'Sec-CH-UA-Mobile': '1',
    'Sec-CH-UA-Platform': 'Android',
    'User-Agent': 'Mozilla/5.0 (Linux; Android 12; M2010J19CG Build/SKQ1.211202.001; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/143.0.7499.192 Mobile Safari/537.36',
    'Origin': 'https://matchapro.web.bps.go.id',
    'Referer': 'https://matchapro.web.bps.go.id/dirgc',
}

# Pastikan Cookie ini selalu yang terbaru
cookies = {
    'XSRF-TOKEN': 'eyJpdiI6IkhYSGdsSGFuMUkrYnpJek9CMDVPL2c9PSIsInZhbHVlIjoiQ0liQ3RERlQ5NGZ0bE5VWXhYZkRNdUY0cDY2bzRhR3d5SWxMbVY0aWpuWkFidHJQNzFNMGRHbHVBcTJaTW85MEJFTzM5Wm5CQ2JGSkZnZTF1OWpnUEIrNXZ0ay82R2NsdnhsRUNkMC9kV1Yxb2dFSHRBaVcyTk5rRGlvZ3JJM04iLCJtYWMiOiJiNTM0Mjg0YzcxNTRkYTBkNzQzMWY0YmRkMmEyMDQ4YTcwZDA2N2FhNGFlN2Y1ODdhMzcwNjY2NGI0YzM2MWZmIiwidGFnIjoiIn0%3D',
    'laravel_session': 'eyJpdiI6IjBPTElmc3labGFjSEpYOHEvelY4T1E9PSIsInZhbHVlIjoiaGRrSzQ5Vm1oUTVFZFhmcUJoQnhocHhQTlVNRkhDaklldGdITEl4VENDQzFmbitycVVoZVRYbEdrUytYdzZUWGcveUxEMUZVYWkyMWlqUml0R2ljdXB5cnVGQ1N5RXNtU0NWR1RSdVVYenhHNzBqR09nUXplZUlNYlZtck9oNWkiLCJtYWMiOiIyY2NkOGExZTdhNDY0OGZhMDdmMWM1Y2E2ZDBhNGI0MjU3ZTdiNjFmNjBiYmZmYjk0NTQxMjNlZjQyMjdkYWQ5IiwidGFnIjoiIn0%3D',
    'TS0151fc2b': '0167a1c861eadc0eba979e180bc3929f64e5350b617cc32402973448dd50de10a7dab994f4e960944852548517e8f5b5deaffb5e13',
    'TS1a53eee7027': '0815dd1fcdab20003e80a9b342dbe569d3825974fe6da87255e83d2b92f834c3f595caad6bf0f3ec0851e97064113000bc34762f27e238376f9a5b9aa769ae096a341d3476ebb5d5369f499aa24b0099beecb1901277f7470a0a061455d98068',
    'BIGipServeriapps_webhost_mars_443.app~iapps_webhost_mars_443_pool': '1418199050.20480.0000',
    'f5avraaaaaaaaaaaaaaaa_session_': 'OKCMEGOFGELKIEFLJDJLOAHLMNMAAHNPDENJJGLKIJNJCFGIECPJBKKFEBNOJFDJMNHDFAPFMPLNINDIPEFALCPFLCNDJPAAJGKKGNFNKKJCPJGHDDDDPKFFMMOLJLKD',

}

def ambil_gc_token():
    try:
        res = session.get(URL_UTAMA, headers=headers, cookies=cookies, verify=False, timeout=15)
        match = re.search(r"let\s+gcSubmitToken\s*=\s*['\"]([^'\"]+)['\"]", res.text)
        return match.group(1) if match else None
    except:
        return None

def request_data(start_index, length):
    payload = {
        '_token': TOKEN_BPS, 
        'start': str(start_index), 
        'length': str(length),
        'provinsi': '118', 
        'kabupaten': '2364', 
        'status_filter': 'semua',
        'f_latlong': 'ADA', 
        'f_gc': 'BELUM'
    }
    try:
        return session.post(URL, headers=headers, cookies=cookies, data=payload, timeout=30, verify=False)
    except Exception as e:
        print(f"Error Koneksi: {e}")
        return None

# --- START LOOP ---
length_per_page = 100
counter_sukses = 0

for i in range(0, 100000, length_per_page):
    print(f"\n--- Mengambil List Data Index {i} ---")
    
    # Retry untuk mengambil list data (URL Utama)
    while True:
        hasil = request_data(i, length_per_page)
        if hasil and hasil.status_code == 200:
            break
        print(f"⚠️ Gagal ambil list data (Status: {hasil.status_code if hasil else 'None'}). Re-try dalam 20s...")
        time.sleep(20)

    data_list = hasil.json().get('data', [])
    
    for j, item in enumerate(data_list):
        if item.get('gcs_result') is None and \
           item.get('status_perusahaan') in ['Aktif', 'Aktif Nonrespons'] and \
           item.get('latlong_status') == 'valid':
            
            # --- FITUR BATCH REST ---
            if counter_sukses > 0 and counter_sukses % 10 == 0:
                durasi_istirahat = random.randint(5, 10) # Rekomendasi: 5-10 MENIT
                print(f"\n☕ [Batch Rest] Berhasil memproses {counter_sukses} item. Istirahat {durasi_istirahat}s...")
                time.sleep(durasi_istirahat)

            # --- LOOP RETRY PER ITEM (Akan terus mencoba sampai sukses) ---
            item_terproses = False
            retry_token_count = 0 # Tambahkan counter ini di luar loop item_terproses
            
            while not item_terproses:
                try:
                    # 1. Ambil Token dengan Logika Smart Back-off
                    gc_token = ambil_gc_token()
                    
                    if not gc_token:
                        retry_token_count += 1
                        # Back-off: semakin sering gagal, semakin lama nunggunya (10s, 20s, 30s... max 300s)
                        jeda_backoff = min(retry_token_count * 10, 300) 
                        print(f"⚠️ Gagal ambil gc_token untuk {item['nama_usaha']}. (Percobaan {retry_token_count})")
                        print(f"⏳ Server berat, menerapkan back-off: Re-try dalam {jeda_backoff}s...")
                        time.sleep(jeda_backoff)
                        continue
                    
                    # Reset counter jika berhasil ambil token
                    retry_token_count = 0 
            
                    payload_konf = {
                        'perusahaan_id': str(item['perusahaan_id']),
                        'latitude': str(item['latitude']),
                        'longitude': str(item['longitude']),
                        'hasilgc': '1',
                        'edit_nama': '0',
                        'edit_alamat': '0',
                        '_token': TOKEN_BPS,
                        'gc_token': gc_token
                    }
                    
                    # 2. Kirim Konfirmasi
                    res_konf = session.post(URL_KONFIRMASI, headers=headers, cookies=cookies, data=payload_konf, verify=False, timeout=20)
                    
                    if res_konf.status_code == 200:
                        counter_sukses += 1
                        print(f"✅ [{counter_sukses}] {item['nama_usaha']} BERHASIL")
                        item_terproses = True 
                        time.sleep(random.uniform(1, 2)) # Durasi asli Anda
                    
                    elif res_konf.status_code == 429:
                        try: msg = res_konf.json().get('message', 'Terlalu banyak permintaan')
                        except: msg = "Limit tercapai"
                        print(f"\n⏳ [WAIT] 429 Terdeteksi: {msg}. Istirahat 11 menit...")
                        time.sleep(720) 
                    
                    elif res_konf.status_code == 419:
                        print("❌ 419 Sesi Habis. Skrip berhenti, silakan ganti Cookie!")
                        sys.exit()
                    else:
                        print(f"❌ Gagal {res_konf.status_code} pada {item['nama_usaha']}. Re-try dalam 5s...")
                        time.sleep(5) # Durasi asli Anda
            
                except requests.exceptions.ConnectionError:
                    print("\n⚠️ [KONEKSI DIPUTUS] Server menolak koneksi. Re-try dalam 10s...")
                    time.sleep(10) # Durasi asli Anda
                except requests.exceptions.Timeout:
                    print("⏳ [TIMEOUT] Server lambat. Re-try dalam 10s...")
                    time.sleep(10) # Durasi asli Anda
                except Exception as e:
                    print(f"❓ Error tidak terduga: {e}. Re-try...")
                    time.sleep(10)
                    
                    
                    
                    