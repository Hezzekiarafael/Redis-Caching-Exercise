import time
from weather_api import get_weather

print("Testing Redis Caching...\n")

# First call - should be slow (2 seconds)
print("Memanggil get_weather('Jakarta') untuk pertama kalinya...")
start = time.time()
result1 = get_weather("Jakarta")
time1 = time.time() - start
print(f"Hasil: {result1}")
print(f"First call: {time1:.2f}s\n")

# Second call - should be fast (< 0.1 second)
print("Memanggil get_weather('Jakarta') untuk kedua kalinya (dari cache)...")
start = time.time()
result2 = get_weather("Jakarta")
time2 = time.time() - start
print(f"Hasil: {result2}")
print(f"Second call (cached): {time2:.2f}s\n")
