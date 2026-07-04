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
