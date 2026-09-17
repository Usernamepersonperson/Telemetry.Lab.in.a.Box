# Telemetry Lab Setup Guide

## Prerequisites

### System Requirements
- Docker Desktop 4.0+ with Docker Compose
- Python 3.8+ (for simulator)
- 4GB RAM minimum, 8GB recommended
- 10GB free disk space

### Network Requirements
- Ports 1883, 3000, 8086, 1880 available
- Internet access for Docker image downloads

## Quick Setup

### 1. Clone and Configure
```bash
# Navigate to project directory
cd Telemetry.Lab.in.a.Box

# Copy environment template
cp .env.example .env

# Edit credentials (optional)
# nano .env
```

### 2. Start the Lab
```bash
# Start all services
make up

# Verify services are running
make status
```

### 3. Access Services
- **Grafana**: http://localhost:3000 (admin/admin)
- **Node-RED**: http://localhost:1880
- **InfluxDB**: http://localhost:8086

## Detailed Setup

### Environment Configuration

Edit `.env` file to customize:

```bash
# Security credentials
MQTT_USERNAME=your_mqtt_user
MQTT_PASSWORD=your_secure_password
INFLUX_TOKEN=your_influx_token

# Service settings
SENSOR_COUNT=10
PUBLISH_INTERVAL=5
```

### Service Configuration

#### MQTT Broker (Mosquitto)

> Updated 2026-09-18: none of this is needed for the default lab any more. `make up` runs a
> one-shot `mosquitto-init` service that writes the password file (in the `mosquitto-auth`
> volume) from `MQTT_USERNAME` / `MQTT_PASSWORD` in `.env`. The manual steps below are only
> for running Mosquitto outside this compose file.

```bash
# Create config directory
mkdir -p docker/mosquitto/config

# Basic configuration
echo "listener 1883
allow_anonymous false
password_file /mosquitto/config/passwd" > docker/mosquitto/config/mosquitto.conf

# Create password file
docker run --rm -v $(pwd)/docker/mosquitto/config:/mosquitto/config eclipse-mosquitto:2.0 mosquitto_passwd -c /mosquitto/config/passwd admin
```

#### InfluxDB Setup
```bash
# Access InfluxDB UI
open http://localhost:8086

# Initial setup will be done automatically via environment variables
# Organization: telemetry-lab
# Bucket: sensors
```

#### Grafana Configuration
```bash
# Access Grafana
open http://localhost:3000

# Login: admin/admin (change on first login)
# InfluxDB datasource will be auto-configured
```

### Python Simulator Setup

```bash
# Navigate to simulator directory
cd sim

# Install dependencies
pip install -r requirements.txt

# Run simulator
python publisher.py
```

## Service Details

### MQTT Topics Structure
```
telemetry/
├── warehouse_a/
│   ├── temperature/temp_001
│   └── humidity/humid_001
├── production_line/
│   └── pressure/pressure_001
└── motor_pump_1/
    └── vibration/vibration_001
```

### Data Format
```json
{
  "sensor_id": "temp_001",
  "sensor_type": "temperature",
  "location": "warehouse_a",
  "value": 22.5,
  "unit": "°C",
  "timestamp": "2024-01-15T10:30:00Z",
  "quality": "good",
  "metadata": {
    "firmware_version": "1.2.3",
    "battery_level": 95,
    "signal_strength": -45
  }
}
```

## Grafana Dashboard Setup

### Dashboard (provisioned automatically since 2026-09-18)
1. Open Grafana (http://localhost:3000)
2. Dashboards → "Telemetry Lab" is already there, wired to the provisioned InfluxDB datasource
3. The source file is `grafana/dashboards/telemetry-dashboard.json`; datasource and provider
   live in `grafana/provisioning/`

### Create Custom Dashboard
```sql
-- Example InfluxDB query for temperature data
from(bucket: "sensors")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "temperature")
  |> filter(fn: (r) => r._field == "value")
```

## Node-RED Flow Setup

### Import Flow
1. Open Node-RED (http://localhost:1880)
2. Menu → Import → Clipboard
3. Paste contents of `flows/flow.json`
4. Deploy the flow

### Configure MQTT Connection
- Server: mosquitto
- Port: 1883
- Username: admin
- Password: telemetry123

## Troubleshooting

### Common Issues

#### Services Won't Start
```bash
# Check Docker status
docker ps -a

# View service logs
make logs

# Restart specific service
docker-compose restart mosquitto
```

#### MQTT Connection Failed
```bash
# Test MQTT connection
mosquitto_pub -h localhost -p 1883 -u admin -P telemetry123 -t test -m "hello"

# Check mosquitto logs
docker logs telemetry-mosquitto
```

#### InfluxDB Connection Issues
```bash
# Check InfluxDB status
curl http://localhost:8086/health

# View InfluxDB logs
docker logs telemetry-influxdb
```

#### Grafana Dashboard Issues
```bash
# Reset Grafana admin password
docker exec -it telemetry-grafana grafana-cli admin reset-admin-password newpassword

# Check Grafana logs
docker logs telemetry-grafana
```

### Performance Tuning

#### High Data Volume
```yaml
# Increase InfluxDB resources in docker-compose.yml
influxdb:
  deploy:
    resources:
      limits:
        memory: 2G
        cpus: '1.0'
```

#### Network Optimization
```bash
# Adjust MQTT QoS levels
# QoS 0: At most once (fastest)
# QoS 1: At least once (reliable)
# QoS 2: Exactly once (slowest)
```

## Security Hardening

### Production Deployment
1. Change all default passwords
2. Enable TLS for MQTT
3. Configure firewall rules
4. Set up log monitoring
5. Implement backup strategy

### TLS Configuration
```bash
# Generate certificates
openssl req -new -x509 -days 365 -extensions v3_ca -keyout ca.key -out ca.crt
openssl genrsa -out server.key 2048
openssl req -out server.csr -key server.key -new
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 365
```

## Backup and Recovery

### Data Backup
```bash
# Backup InfluxDB data
docker exec telemetry-influxdb influx backup /tmp/backup
docker cp telemetry-influxdb:/tmp/backup ./backup

# Backup Grafana dashboards
curl -u admin:admin http://localhost:3000/api/search | jq -r '.[] | select(.type == "dash-db") | .uid' | xargs -I {} curl -u admin:admin http://localhost:3000/api/dashboards/uid/{} > grafana-backup.json
```

### Recovery
```bash
# Restore InfluxDB data
docker cp ./backup telemetry-influxdb:/tmp/backup
docker exec telemetry-influxdb influx restore /tmp/backup
```

## Next Steps

1. Customize sensor types and locations
2. Add more complex alerting rules
3. Integrate with external systems
4. Implement data archival
5. Add user authentication
6. Scale for production workloads