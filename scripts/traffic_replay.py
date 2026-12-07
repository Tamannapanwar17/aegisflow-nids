import random
import time
import urllib.request
import json

GATEWAY_URL = "http://localhost:8080/api/ingest"

SAMPLES = [
    {"type": "BENIGN", "features": [0.5, 0.4, 0.2, 0.5, 0.4, 0.6]},
    {"type": "DDoS", "features": [0.3, 1.1, 5.4, 0.2, 0.8, 0.1]},
    {"type": "PortScan", "features": [0.1, 0.3, 0.5, 0.2, 0.3, 0.01]},
    {"type": "BruteForce", "features": [0.8, 4.9, 0.4, 0.6, 0.7, 0.2]},
]

def send_flow():
    sample = random.choice(SAMPLES)
    payload = {
        "src_ip": f"185.220.101.{random.randint(1, 254)}",
        "dst_ip": "10.0.1.50",
        "dst_port": random.choice([22, 80, 443, 3306]),
        "features": sample["features"],
    }
    req = urllib.request.Request(
        GATEWAY_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode())
        print(f"Sent {sample['type']:10s} -> Gateway Response: {result['status']} ({result.get('attack_type', result.get('reason'))})")

if __name__ == "__main__":
    print("Streaming simulated network flows to AegisFlow Java Gateway...")
    for _ in range(15):
        send_flow()
        time.sleep(0.5)
