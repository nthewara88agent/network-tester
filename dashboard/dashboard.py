#!/usr/bin/env python3
"""
Dashboard - Web UI to display network testing metrics from Redis
"""
import os
import time
import redis
from flask import Flask, render_template, jsonify

app = Flask(__name__)

# Redis connection
REDIS_HOST = os.environ.get('REDIS_HOST', 'localhost')
redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/stats')
def get_stats():
    """API endpoint returning current statistics"""
    try:
        # Get basic counters
        total_sent = int(redis_client.get('stats:total_sent') or 0)
        total_success = int(redis_client.get('stats:total_success') or 0)
        total_failed = int(redis_client.get('stats:total_failed') or 0)
        total_received = int(redis_client.get('stats:total_received') or 0)
        
        # Calculate success rate
        success_rate = (total_success / total_sent * 100) if total_sent > 0 else 0
        
        # Get latencies and calculate average
        latencies = redis_client.lrange('stats:latencies', 0, 99)
        latencies = [float(l) for l in latencies]
        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        min_latency = min(latencies) if latencies else 0
        max_latency = max(latencies) if latencies else 0
        
        # Get per-sender stats
        sender_keys = redis_client.keys('stats:sender:*:sent')
        senders = {}
        for key in sender_keys:
            sender_id = key.split(':')[2]
            sent = int(redis_client.get(f'stats:sender:{sender_id}:sent') or 0)
            success = int(redis_client.get(f'stats:sender:{sender_id}:success') or 0)
            failed = int(redis_client.get(f'stats:sender:{sender_id}:failed') or 0)
            senders[sender_id] = {
                'sent': sent,
                'success': success,
                'failed': failed,
                'success_rate': (success / sent * 100) if sent > 0 else 0
            }
        
        # Get per-receiver stats
        receiver_keys = redis_client.keys('stats:received_by:*')
        receivers = {}
        for key in receiver_keys:
            receiver_id = key.split(':')[2]
            received = int(redis_client.get(key) or 0)
            receivers[receiver_id] = {'received': received}
        
        return jsonify({
            'total_sent': total_sent,
            'total_success': total_success,
            'total_failed': total_failed,
            'total_received': total_received,
            'success_rate': round(success_rate, 2),
            'avg_latency': round(avg_latency, 2),
            'min_latency': round(min_latency, 2),
            'max_latency': round(max_latency, 2),
            'senders': senders,
            'receivers': receivers,
            'recent_latencies': latencies[:50],
            'timestamp': time.time()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reset', methods=['POST'])
def reset_stats():
    """Reset all statistics"""
    try:
        keys = redis_client.keys('stats:*')
        if keys:
            redis_client.delete(*keys)
        return jsonify({'status': 'ok', 'message': 'Stats reset'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('DASHBOARD_PORT', 8080))
    print(f"Dashboard starting on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
