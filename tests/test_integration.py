#!/usr/bin/env python3
"""
Integration tests for network-tester components
Run with: python -m pytest tests/ or python tests/test_integration.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fakeredis
import threading
import time
import requests

def test_receiver_health():
    """Test receiver health endpoint"""
    import receiver.receiver as receiver_mod
    fake_redis = fakeredis.FakeRedis(decode_responses=True)
    receiver_mod.redis_client = fake_redis
    
    with receiver_mod.app.test_client() as client:
        resp = client.get('/health')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['status'] == 'healthy'
    print("✅ test_receiver_health passed")

def test_receiver_ping():
    """Test receiver ping endpoint records metrics"""
    import receiver.receiver as receiver_mod
    fake_redis = fakeredis.FakeRedis(decode_responses=True)
    receiver_mod.redis_client = fake_redis
    
    with receiver_mod.app.test_client() as client:
        resp = client.get('/ping?sender_id=test-sender')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['status'] == 'ok'
        
        # Verify Redis metrics
        total = fake_redis.get('stats:total_received')
        assert total == '1'
    print("✅ test_receiver_ping passed")

def test_dashboard_stats():
    """Test dashboard stats API"""
    import dashboard.dashboard as dashboard_mod
    fake_redis = fakeredis.FakeRedis(decode_responses=True)
    dashboard_mod.redis_client = fake_redis
    
    # Seed some data
    fake_redis.set('stats:total_sent', 100)
    fake_redis.set('stats:total_success', 95)
    fake_redis.set('stats:total_failed', 5)
    
    with dashboard_mod.app.test_client() as client:
        resp = client.get('/api/stats')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['total_sent'] == 100
        assert data['success_rate'] == 95.0
    print("✅ test_dashboard_stats passed")

def test_dashboard_reset():
    """Test dashboard reset API"""
    import dashboard.dashboard as dashboard_mod
    fake_redis = fakeredis.FakeRedis(decode_responses=True)
    dashboard_mod.redis_client = fake_redis
    
    fake_redis.set('stats:total_sent', 100)
    
    with dashboard_mod.app.test_client() as client:
        resp = client.post('/api/reset')
        assert resp.status_code == 200
        
        # Verify stats are cleared
        assert fake_redis.get('stats:total_sent') is None
    print("✅ test_dashboard_reset passed")

def test_sender_to_receiver_tcp():
    """End-to-end test: sender -> receiver over TCP"""
    import receiver.receiver as receiver_mod
    fake_redis = fakeredis.FakeRedis(decode_responses=True)
    receiver_mod.redis_client = fake_redis
    
    # Start receiver
    def run_receiver():
        receiver_mod.app.run(host='127.0.0.1', port=15002, threaded=True, use_reloader=False)
    
    server = threading.Thread(target=run_receiver, daemon=True)
    server.start()
    time.sleep(0.5)
    
    # Send requests
    success = 0
    for _ in range(5):
        try:
            resp = requests.get('http://127.0.0.1:15002/ping?sender_id=test', timeout=2)
            if resp.status_code == 200:
                success += 1
        except:
            pass
    
    assert success == 5, f"Expected 5 successes, got {success}"
    assert fake_redis.get('stats:total_received') == '5'
    print("✅ test_sender_to_receiver_tcp passed")

if __name__ == '__main__':
    test_receiver_health()
    test_receiver_ping()
    test_dashboard_stats()
    test_dashboard_reset()
    test_sender_to_receiver_tcp()
    print("\n🎉 All tests passed!")
