#!/usr/bin/env python3
"""
Sender - Sends test requests to receiver and logs metrics to Redis
"""
import os
import time
import threading
import requests
import redis
from datetime import datetime

# Configuration
REDIS_HOST = os.environ.get('REDIS_HOST', 'localhost')
RECEIVER_URL = os.environ.get('RECEIVER_URL', 'http://localhost:5001')
REQUESTS_PER_SECOND = float(os.environ.get('REQUESTS_PER_SECOND', 10))
SENDER_ID = os.environ.get('SENDER_ID', 'sender-1')

# Redis connection
redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

def send_request():
    """Send a single test request to the receiver"""
    start_time = time.time()
    success = False
    latency = 0
    
    try:
        response = requests.get(
            f"{RECEIVER_URL}/ping",
            params={'sender_id': SENDER_ID},
            timeout=5
        )
        latency = (time.time() - start_time) * 1000  # Convert to ms
        success = response.status_code == 200
    except requests.exceptions.RequestException as e:
        latency = (time.time() - start_time) * 1000
        success = False
    
    # Record metrics in Redis
    pipe = redis_client.pipeline()
    pipe.incr('stats:total_sent')
    pipe.incr(f'stats:sender:{SENDER_ID}:sent')
    
    if success:
        pipe.incr('stats:total_success')
        pipe.incr(f'stats:sender:{SENDER_ID}:success')
        pipe.lpush('stats:latencies', latency)
        pipe.ltrim('stats:latencies', 0, 999)  # Keep last 1000
    else:
        pipe.incr('stats:total_failed')
        pipe.incr(f'stats:sender:{SENDER_ID}:failed')
    
    pipe.execute()
    
    return success, latency

def main():
    """Main loop - sends requests at configured rate"""
    print(f"Sender {SENDER_ID} starting...")
    print(f"Target: {RECEIVER_URL}")
    print(f"Rate: {REQUESTS_PER_SECOND} requests/second")
    
    # Wait for receiver to be ready
    time.sleep(3)
    
    interval = 1.0 / REQUESTS_PER_SECOND
    
    while True:
        start = time.time()
        success, latency = send_request()
        
        status = "✓" if success else "✗"
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {SENDER_ID} -> {status} ({latency:.1f}ms)")
        
        # Sleep to maintain rate
        elapsed = time.time() - start
        if elapsed < interval:
            time.sleep(interval - elapsed)

if __name__ == '__main__':
    main()
