# Azure VM Deployment Guide

## Quick Start (Single VM)

```bash
# 1. Install Docker
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER
# Log out and back in

# 2. Clone and run
git clone https://github.com/nthewara88agent/network-tester.git
cd network-tester
docker compose up -d

# 3. Access dashboard
echo "Dashboard: http://$(hostname -I | awk '{print $1}'):8080"
```

## Multi-VM Distributed Setup

For testing network connectivity between VMs:

### Architecture
```
┌─────────────────┐         ┌─────────────────┐
│      VM1        │         │      VM2        │
│  ┌───────────┐  │  HTTP   │  ┌───────────┐  │
│  │  Sender   │──┼────────►│  │ Receiver  │  │
│  └───────────┘  │   TCP   │  └───────────┘  │
└────────┬────────┘         └────────┬────────┘
         │                           │
         │      ┌─────────────────┐  │
         │      │      VM3        │  │
         └─────►│  ┌───────────┐  │◄─┘
                │  │   Redis   │  │
                │  ├───────────┤  │
                │  │ Dashboard │  │
                │  └───────────┘  │
                └─────────────────┘
```

### VM3: Redis + Dashboard (Central)
```bash
# Install Docker first (see above)
docker network create nettest

# Start Redis
docker run -d --name redis --network nettest \
  -p 6379:6379 --restart unless-stopped \
  redis:alpine

# Start Dashboard  
docker run -d --name dashboard --network nettest \
  -p 8080:8080 --restart unless-stopped \
  -e REDIS_HOST=redis \
  ghcr.io/nthewara88agent/network-tester-dashboard:latest
```

### VM2: Receiver
```bash
# Replace <VM3_IP> with Redis VM's private IP
docker run -d --name receiver \
  -p 5001:5001 --restart unless-stopped \
  -e REDIS_HOST=<VM3_IP> \
  -e RECEIVER_ID=receiver-vm2 \
  ghcr.io/nthewara88agent/network-tester-receiver:latest
```

### VM1: Sender
```bash
# Replace IPs accordingly
docker run -d --name sender \
  --restart unless-stopped \
  -e REDIS_HOST=<VM3_IP> \
  -e RECEIVER_URL=http://<VM2_IP>:5001 \
  -e SENDER_ID=sender-vm1 \
  -e REQUESTS_PER_SECOND=10 \
  ghcr.io/nthewara88agent/network-tester-sender:latest
```

## Azure NSG Rules Required

| Rule | Port | Protocol | Direction | Purpose |
|------|------|----------|-----------|---------|
| Redis | 6379 | TCP | Inbound | Metrics storage |
| Receiver | 5001 | TCP | Inbound | Test endpoint |
| Dashboard | 8080 | TCP | Inbound | Web UI |

## Scaling

Add more senders/receivers with unique IDs:

```bash
# Multiple senders on same VM
docker run -d --name sender-2 \
  -e SENDER_ID=sender-vm1-2 \
  -e RECEIVER_URL=http://<RECEIVER_IP>:5001 \
  -e REDIS_HOST=<REDIS_IP> \
  ghcr.io/nthewara88agent/network-tester-sender:latest

# Multiple receivers (different ports)
docker run -d --name receiver-2 \
  -p 5002:5001 \
  -e RECEIVER_ID=receiver-vm2-2 \
  -e REDIS_HOST=<REDIS_IP> \
  ghcr.io/nthewara88agent/network-tester-receiver:latest
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_HOST` | `redis` | Redis server hostname/IP |
| `RECEIVER_URL` | `http://receiver:5001` | Target for sender |
| `SENDER_ID` | `sender-1` | Unique sender identifier |
| `RECEIVER_ID` | `receiver-1` | Unique receiver identifier |
| `REQUESTS_PER_SECOND` | `10` | Sender request rate |

## Monitoring

Access the dashboard at `http://<DASHBOARD_VM_IP>:8080`

API endpoint for automation:
```bash
curl http://<DASHBOARD_VM_IP>:8080/api/stats
```
