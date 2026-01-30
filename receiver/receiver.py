#!/usr/bin/env python3
"""
Receiver - Accepts incoming test requests and logs metrics to Redis
"""
import os
import time
import redis
from flask import Flask, jsonify, request

app = Flask(__name__)

# Redis connection
redis_host = os.environ.get('REDIS_HOST', 'localhost')
redis_client = redis.Redis(host=redis_host, port=6379, decode_responses=True)

# Receiver identity
RECEIVER_ID = os.environ.get('RECEIVER_ID', 'receiver-1')

@app.route('/ping', methods=['GET', 'POST'])
def ping():
    """Endpoint that receives test requests"""
    timestamp = time.time()
    sender_id = request.args.get('sender_id', 'unknown')
    
    # Record successful request in Redis
    pipe = redis_client.pipeline()
    pipe.incr('stats:total_received')
    pipe.incr(f'stats:received_by:{RECEIVER_ID}')
    pipe.incr(f'stats:sent_by:{sender_id}')
    pipe.lpush('stats:recent_requests', f'{timestamp}:{sender_id}:{RECEIVER_ID}')
    pipe.ltrim('stats:recent_requests', 0, 999)  # Keep last 1000
    pipe.execute()
    
    return jsonify({
        'status': 'ok',
        'receiver_id': RECEIVER_ID,
        'timestamp': timestamp
    })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'receiver_id': RECEIVER_ID})

if __name__ == '__main__':
    port = int(os.environ.get('RECEIVER_PORT', 5001))
    print(f"Receiver {RECEIVER_ID} starting on port {port}")
    app.run(host='0.0.0.0', port=port, threaded=True)
