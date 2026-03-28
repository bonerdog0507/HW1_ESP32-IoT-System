import time
import random
import requests
import json

URL = "http://localhost:5005/sensor"
DEVICE_ID = "esp32_sim_01"

def simulate():
    print(f"Starting ESP32 Simulator [{DEVICE_ID}]...")
    print(f"Target URL: {URL}")
    while True:
        try:
            temp = round(random.uniform(20.0, 35.0), 2)
            hum = round(random.uniform(40.0, 80.0), 2)
            ts = int(time.time())
            
            payload = {
                "device_id": DEVICE_ID,
                "temperature": temp,
                "humidity": hum,
                "timestamp": ts
            }
            
            response = requests.post(URL, json=payload, timeout=2)
            if response.status_code == 201:
                print(f"Sent: {payload} | Status: {response.status_code}")
            else:
                print(f"Failed to send: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            
        time.sleep(5)

if __name__ == "__main__":
    simulate()
