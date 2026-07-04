# Cache Report

## 1. Screenshot Hasil Test

![Hasil Test](screenshots.png)

## 2. Kode yang Dimodifikasi (`weather_api.py`)
```python
import requests
import time
import json
import redis

# Konfigurasi Redis
redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def get_weather(city):
    """Simulasi API call yang lambat dengan caching"""
    cache_key = f"weather_{city}"
    
    # Cek cache dulu
    cached_data = redis_client.get(cache_key)
    
    if cached_data:
        # Kalau ada, return dari cache
        return json.loads(cached_data)
        
    # Kalau tidak ada, call API, simpan ke cache, return
    time.sleep(2) # Simulate slow API
    
    # Mock respons dari API jika api.example.com tidak bisa diakses
    try:
        response = requests.get(f"https://api.example.com/weather/{city}", timeout=2)
        response.raise_for_status()
        data = response.json()
    except Exception:
        # Gunakan mock data jika API gagal
        data = {
            "city": city,
            "temperature": "32°C",
            "condition": "Sunny",
            "note": "Mocked data because api.example.com is unreachable"
        }
        
    # Set cache expiry 5 menit (300 detik)
    redis_client.setex(cache_key, 300, json.dumps(data))
    
    return data
```

## 3. Redis Commands yang Digunakan
Dalam implementasi ini, perintah Redis yang digunakan via library Python meliputi:
- **GET**: Digunakan untuk mengambil data dari cache (mengambil nilai dari kunci `weather_{city}`).
- **SETEX**: Digunakan untuk menyimpan data ke cache sekaligus menetapkan waktu kedaluwarsa (EXPIRE) 300 detik (5 menit) dalam satu command atomik.

Jika dijalankan secara manual di Redis CLI, perubahannya setara dengan:
- `GET weather_Jakarta`
- `SET weather_Jakarta "{\"city\": \"Jakarta\"...}"`
- `EXPIRE weather_Jakarta 300`

## 4. Jawaban Pertanyaan

**Q1: Kenapa response time berbeda?**
**A1:** Pada pemanggilan pertama (cache miss), sistem menjalankan seluruh fungsi secara utuh, termasuk operasi simulasi yang memakan waktu (fungsi `time.sleep(2)` dan request HTTP) sehingga total waktu mencapai lebih dari 2 detik. Pada pemanggilan kedua, data sudah tersedia di dalam memori Redis (cache hit). Redis, yang berbasis in-memory (RAM), mampu mengembalikan data secara langsung dengan kecepatan sangat tinggi (sekitar ~0.00 detik), sehingga melewati seluruh eksekusi lambat pada kode aslinya.

**Q2: Apa keuntungan caching?**
**A2:** 
- **Meningkatkan Kecepatan Respon (Performance):** Waktu tunggu bagi user (latency) menjadi drastis lebih kecil karena data langsung dikembalikan dari memori.
- **Menghemat Resource (Efisiensi):** Mengurangi beban komputasi server utama serta jumlah query ke database, karena operasi mahal tidak perlu dieksekusi berulang-ulang untuk request yang identik.
- **Mencegah Rate Limiting (API Limits):** Jika sistem bergantung pada External/Third-party API berbayar, caching secara signifikan mengurangi frekuensi pemanggilan (API Calls).

**Q3: Kapan sebaiknya tidak menggunakan cache?**
**A3:** 
- **Saat Data Bersifat Sangat Real-Time/Dinamis:** Ketika informasi dapat berubah di setiap detik (misal skor live pertandingan bola, perubahan harga trading/saham menit-per-menit), caching bisa menyebabkan pengguna menerima data usang.
- **Saat Data Bersifat Sangat Sensitif/Rahasia:** Informasi personal rahasia, saldo bank, atau token otentikasi tidak disarankan untuk dicache dalam shared-cache karena risiko kebocoran data lebih tinggi jika cache diakses sembarangan.
- **Saat Data Hanya Diakses Sekali:** Jika data jarang atau bahkan tidak pernah dipanggil kembali dalam waktu dekat, menyimpannya di memory (RAM) justru menjadi pemborosan kapasitas cache itu sendiri.
