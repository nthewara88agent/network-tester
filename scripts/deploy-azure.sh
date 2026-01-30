#!/bin/bash
# Azure VM Deployment Script for Network Tester
# Run this on your Azure VMs after installing Docker

set -e

# Configuration
REGISTRY="${REGISTRY:-ghcr.io/nthewara88agent}"  # Change to your registry
NETWORK_NAME="nettest"

echo "🔌 Network Tester - Azure VM Deployment"
echo "========================================"

# Create network if it doesn't exist
docker network create $NETWORK_NAME 2>/dev/null || true

case "$1" in
  redis)
    echo "Starting Redis..."
    docker run -d \
      --name redis \
      --network $NETWORK_NAME \
      --restart unless-stopped \
      -p 6379:6379 \
      redis:alpine
    echo "✅ Redis started"
    ;;
    
  receiver)
    RECEIVER_ID="${2:-receiver-$(hostname)}"
    REDIS_HOST="${REDIS_HOST:-redis}"
    echo "Starting Receiver: $RECEIVER_ID"
    docker run -d \
      --name "receiver-$RECEIVER_ID" \
      --network $NETWORK_NAME \
      --restart unless-stopped \
      -e REDIS_HOST=$REDIS_HOST \
      -e RECEIVER_ID=$RECEIVER_ID \
      -p 5001:5001 \
      $REGISTRY/network-tester-receiver:latest
    echo "✅ Receiver started: $RECEIVER_ID"
    ;;
    
  sender)
    SENDER_ID="${2:-sender-$(hostname)}"
    RECEIVER_URL="${RECEIVER_URL:-http://receiver:5001}"
    REDIS_HOST="${REDIS_HOST:-redis}"
    RPS="${REQUESTS_PER_SECOND:-10}"
    echo "Starting Sender: $SENDER_ID -> $RECEIVER_URL"
    docker run -d \
      --name "sender-$SENDER_ID" \
      --network $NETWORK_NAME \
      --restart unless-stopped \
      -e REDIS_HOST=$REDIS_HOST \
      -e RECEIVER_URL=$RECEIVER_URL \
      -e SENDER_ID=$SENDER_ID \
      -e REQUESTS_PER_SECOND=$RPS \
      $REGISTRY/network-tester-sender:latest
    echo "✅ Sender started: $SENDER_ID"
    ;;
    
  dashboard)
    REDIS_HOST="${REDIS_HOST:-redis}"
    echo "Starting Dashboard..."
    docker run -d \
      --name dashboard \
      --network $NETWORK_NAME \
      --restart unless-stopped \
      -e REDIS_HOST=$REDIS_HOST \
      -p 8080:8080 \
      $REGISTRY/network-tester-dashboard:latest
    echo "✅ Dashboard started on port 8080"
    ;;
    
  all)
    $0 redis
    sleep 2
    $0 receiver
    $0 sender
    $0 dashboard
    echo ""
    echo "🎉 All services started!"
    echo "   Dashboard: http://$(hostname -I | awk '{print $1}'):8080"
    ;;
    
  stop)
    echo "Stopping all containers..."
    docker stop redis receiver-* sender-* dashboard 2>/dev/null || true
    docker rm redis receiver-* sender-* dashboard 2>/dev/null || true
    echo "✅ Stopped"
    ;;
    
  *)
    echo "Usage: $0 {redis|receiver|sender|dashboard|all|stop}"
    echo ""
    echo "Environment variables:"
    echo "  REGISTRY           - Container registry (default: ghcr.io/nthewara88agent)"
    echo "  REDIS_HOST         - Redis hostname (default: redis)"
    echo "  RECEIVER_URL       - Receiver URL for sender (default: http://receiver:5001)"
    echo "  REQUESTS_PER_SECOND - Request rate (default: 10)"
    echo ""
    echo "Examples:"
    echo "  $0 all                    # Start all on single VM"
    echo "  $0 redis                  # Start Redis only"
    echo "  $0 receiver vm1           # Start receiver with ID 'vm1'"
    echo "  $0 sender vm1             # Start sender with ID 'vm1'"
    echo ""
    echo "Multi-VM setup:"
    echo "  VM1: $0 redis && $0 dashboard"
    echo "  VM2: REDIS_HOST=<vm1-ip> $0 receiver"
    echo "  VM3: REDIS_HOST=<vm1-ip> RECEIVER_URL=http://<vm2-ip>:5001 $0 sender"
    exit 1
    ;;
esac
