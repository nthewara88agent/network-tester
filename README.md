# Network Tester

A containerized network testing tool with sender, receiver, and dashboard components. Uses Redis for metrics aggregation, allowing you to scale senders and receivers independently.

## Architecture

```
┌──────────┐     HTTP      ┌──────────┐
│  Sender  │──────────────→│ Receiver │
│    (n)   │               │    (n)   │
└────┬─────┘               └────┬─────┘
     │                          │
     │    Metrics (Redis)       │
     └──────────┬───────────────┘
                ↓
         ┌──────────┐
         │  Redis   │
         └────┬─────┘
              │
              ↓
        ┌──────────┐
        │Dashboard │ ← http://localhost:8080
        └──────────┘
```

## Quick Start

```bash
# Start all services
docker-compose up -d

# View the dashboard
open http://localhost:8080

# View logs
docker-compose logs -f sender

# Stop all services
docker-compose down
```

## Scaling

Scale senders or receivers to test with more load:

```bash
# Run 3 senders
docker-compose up -d --scale sender=3

# Run 2 receivers
docker-compose up -d --scale receiver=2
```

## Configuration

### Sender Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `RECEIVER_URL` | `http://receiver:5001` | Target receiver URL |
| `REQUESTS_PER_SECOND` | `10` | Request rate per sender |
| `SENDER_ID` | `sender-1` | Unique sender identifier |
| `REDIS_HOST` | `redis` | Redis hostname |

### Receiver Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `RECEIVER_PORT` | `5001` | Port to listen on |
| `RECEIVER_ID` | `receiver-1` | Unique receiver identifier |
| `REDIS_HOST` | `redis` | Redis hostname |

## Dashboard Features

- **Real-time metrics** - Updates every second
- **Latency graph** - Shows recent request latencies
- **Per-sender stats** - Track individual sender performance
- **Per-receiver stats** - Track load distribution across receivers
- **Reset button** - Clear all statistics

## Endpoints

### Receiver
- `GET /ping` - Test endpoint (records metrics)
- `GET /health` - Health check

### Dashboard
- `GET /` - Dashboard UI
- `GET /api/stats` - JSON stats endpoint
- `POST /api/reset` - Reset all statistics

## Development

Run locally without Docker:

```bash
# Start Redis
docker run -d -p 6379:6379 redis:alpine

# Terminal 1: Receiver
cd receiver && pip install -r requirements.txt && python receiver.py

# Terminal 2: Sender
cd sender && pip install -r requirements.txt && python sender.py

# Terminal 3: Dashboard
cd dashboard && pip install -r requirements.txt && python dashboard.py
```

## License

MIT
