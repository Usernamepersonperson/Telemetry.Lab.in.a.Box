# Telemetry Lab Architecture

## Overview

The Telemetry Lab in a Box demonstrates a complete IIoT data pipeline using containerized services. This architecture mirrors real-world industrial telemetry systems like those used by Aartesys.

## Data Flow Architecture

```
[Sensors] → [MQTT Broker] → [Telegraf] → [InfluxDB] → [Grafana]
                ↓
           [Node-RED Alerts]
```

## Component Architecture

### 1. MQTT Broker (Mosquitto)
- **Purpose**: Message queuing and routing
- **Security**: Authentication, TLS encryption
- **Topics**: `telemetry/{location}/{sensor_type}/{sensor_id}`
- **QoS**: Level 1 (at least once delivery)

### 2. Time-Series Database (InfluxDB)
- **Purpose**: High-performance time-series data storage
- **Features**: Automatic retention policies, compression
- **Organization**: telemetry-lab
- **Bucket**: sensors

### 3. Data Bridge (Telegraf)
- **Purpose**: MQTT to InfluxDB data pipeline
- **Features**: Data transformation, buffering, retry logic
- **Input**: MQTT consumer
- **Output**: InfluxDB writer

### 4. Visualization (Grafana)
- **Purpose**: Real-time dashboards and monitoring
- **Features**: Time-series charts, alerts, annotations
- **Data Source**: InfluxDB
- **Dashboards**: Sensor overview, location-based views

### 5. Alert Processing (Node-RED)
- **Purpose**: Complex event processing and notifications
- **Features**: Threshold monitoring, alert routing
- **Input**: MQTT sensor data
- **Output**: Alert notifications

### 6. Sensor Simulator (Python)
- **Purpose**: Generate realistic sensor data
- **Features**: Multiple sensor types, realistic variations
- **Protocol**: MQTT with JSON payloads
- **Sensors**: Temperature, Humidity, Pressure, Vibration, Power

## Security Architecture

### Network Security
- Isolated Docker network (172.20.0.0/16)
- Service-to-service communication only
- No direct external access to databases

### Authentication & Authorization
- MQTT broker requires username/password
- InfluxDB token-based authentication
- Grafana admin credentials
- Environment-based secret management

### Data Security
- TLS encryption for MQTT (configurable)
- Audit logging enabled
- No hardcoded credentials
- Secure defaults with override capability

## Deployment Architecture

### Container Strategy
- Multi-service Docker Compose
- Named volumes for data persistence
- Health checks for service monitoring
- Restart policies for reliability

### Configuration Management
- Environment variables for secrets
- Volume mounts for configuration files
- Centralized logging
- Service discovery via container names

## Scalability Considerations

### Horizontal Scaling
- Multiple MQTT brokers with load balancing
- InfluxDB clustering for high availability
- Grafana federation for distributed dashboards

### Vertical Scaling
- Resource limits and requests
- Memory and CPU optimization
- Storage volume sizing

## Monitoring & Observability

### Metrics Collection
- Service health endpoints
- MQTT broker statistics
- InfluxDB performance metrics
- Grafana usage analytics

### Logging Strategy
- Centralized log aggregation
- Structured JSON logging
- Log retention policies
- Error alerting

## Integration Points

### External Systems
- REST APIs for data export
- Webhook notifications
- SCADA system integration
- Cloud platform connectivity

### Data Export
- InfluxDB backup/restore
- Grafana dashboard export
- Historical data archival
- Real-time streaming APIs

## Performance Specifications

### Throughput
- MQTT: 10,000+ messages/second
- InfluxDB: 100,000+ points/second
- Grafana: Real-time dashboard updates

### Latency
- End-to-end: < 100ms
- MQTT publish: < 10ms
- Database write: < 50ms
- Dashboard update: < 1s

### Storage
- Time-series compression: 90%+ reduction
- Retention policies: Configurable
- Backup strategy: Automated daily

## Compliance & Standards

### Industrial Standards
- MQTT 3.1.1/5.0 compliance
- Time-series data best practices
- IIoT security guidelines

### Regulatory Considerations
- GDPR data handling (if applicable)
- Audit trail requirements
- Data retention policies
- Access control logging