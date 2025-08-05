# Security Guidelines

## Overview

Security is implemented from day-one in this telemetry lab, following IIoT best practices and addressing common vulnerabilities in industrial systems.

## MQTT Security

### Authentication
- **Requirement**: All MQTT connections require username/password
- **Implementation**: Mosquitto password file with encrypted passwords
- **Default**: admin/telemetry123 (change in production)

### TLS Encryption
```bash
# Enable TLS in mosquitto.conf
listener 8883
cafile /mosquitto/config/ca.crt
certfile /mosquitto/config/server.crt
keyfile /mosquitto/config/server.key
require_certificate false
```

### Access Control
```bash
# Topic-based ACL in mosquitto.conf
acl_file /mosquitto/config/acl.conf

# Example ACL rules
user admin
topic readwrite #

user sensor_client
topic write telemetry/+/+/+
topic read telemetry/alerts
```

## Network Security

### Container Isolation
- Dedicated Docker network (172.20.0.0/16)
- No direct external database access
- Service-to-service communication only

### Port Exposure
```yaml
# Only expose necessary ports
ports:
  - "1883:1883"  # MQTT - consider firewall rules
  - "3000:3000"  # Grafana - web interface only
  # 8086 not exposed - InfluxDB internal only
```

### Firewall Configuration
```bash
# Example iptables rules
iptables -A INPUT -p tcp --dport 1883 -s 192.168.1.0/24 -j ACCEPT
iptables -A INPUT -p tcp --dport 3000 -s 192.168.1.0/24 -j ACCEPT
iptables -A INPUT -p tcp --dport 1883 -j DROP
```

## Database Security

### InfluxDB Authentication
- Token-based authentication required
- Organization-scoped access control
- API key rotation capability

### Data Encryption
```yaml
# InfluxDB TLS configuration
influxdb:
  environment:
    - INFLUXD_TLS_CERT=/etc/ssl/certs/influxdb.crt
    - INFLUXD_TLS_KEY=/etc/ssl/private/influxdb.key
```

### Backup Security
```bash
# Encrypted backups
influx backup --token $INFLUX_TOKEN /backup | gpg --cipher-algo AES256 --compress-algo 1 --symmetric --output backup.gpg
```

## Application Security

### Environment Variables
- No hardcoded credentials
- Secure secret management
- Environment-specific configurations

### Input Validation
```python
# Sensor data validation
def validate_sensor_data(data):
    required_fields = ['sensor_id', 'value', 'timestamp']
    if not all(field in data for field in required_fields):
        raise ValueError("Missing required fields")
    
    if not isinstance(data['value'], (int, float)):
        raise ValueError("Invalid value type")
```

### Error Handling
```python
# Secure error messages
try:
    process_sensor_data(data)
except Exception as e:
    logger.error(f"Data processing error: {type(e).__name__}")
    # Don't expose internal details
    return {"error": "Processing failed"}
```

## Monitoring & Auditing

### Audit Logging
```yaml
# Enable audit logging
mosquitto:
  volumes:
    - ./logs/audit.log:/mosquitto/log/audit.log
  environment:
    - MOSQUITTO_LOG_TYPE=all
```

### Security Monitoring
```python
# Failed authentication tracking
def track_failed_auth(client_id, username):
    logger.warning(f"Failed auth attempt: {client_id} / {username}")
    # Implement rate limiting/blocking logic
```

### Log Analysis
```bash
# Monitor for security events
tail -f logs/audit.log | grep -E "(CONNECT|AUTH|DISCONNECT)"

# Alert on suspicious patterns
grep "authentication failed" logs/audit.log | wc -l
```

## Vulnerability Management

### Common IIoT Vulnerabilities

#### 1. Unauthenticated MQTT Brokers
- **Risk**: Data interception, command injection
- **Mitigation**: Mandatory authentication, ACL controls
- **Status**: ✅ Implemented

#### 2. Unencrypted Communications
- **Risk**: Man-in-the-middle attacks
- **Mitigation**: TLS encryption, certificate validation
- **Status**: 🔧 Configurable

#### 3. Default Credentials
- **Risk**: Unauthorized access
- **Mitigation**: Force password changes, strong defaults
- **Status**: ⚠️ Change defaults

#### 4. Exposed Database Ports
- **Risk**: Direct database access
- **Mitigation**: Internal-only access, authentication
- **Status**: ✅ Implemented

### Security Scanning
```bash
# Container vulnerability scanning
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy image eclipse-mosquitto:2.0

# Network port scanning
nmap -sS -O localhost
```

## Compliance Considerations

### GDPR (if applicable)
- Data minimization principles
- Right to erasure implementation
- Consent management
- Data processing records

### Industrial Standards
- IEC 62443 (Industrial Communication Networks)
- NIST Cybersecurity Framework
- ISO 27001 compliance

### Audit Requirements
```sql
-- Audit trail queries
SELECT * FROM audit_log 
WHERE event_type = 'authentication_failure' 
AND timestamp > NOW() - INTERVAL '24 hours';
```

## Incident Response

### Security Event Detection
```python
# Automated threat detection
def detect_anomalies(sensor_data):
    if sensor_data['value'] > CRITICAL_THRESHOLD:
        alert_security_team("Potential sensor tampering detected")
    
    if sensor_data['metadata']['signal_strength'] < -90:
        alert_security_team("Possible jamming attack")
```

### Response Procedures
1. **Immediate**: Isolate affected systems
2. **Assessment**: Determine scope and impact
3. **Containment**: Prevent further damage
4. **Recovery**: Restore normal operations
5. **Lessons Learned**: Update security measures

### Emergency Contacts
```yaml
# Security contact information
security_team:
  email: security@company.com
  phone: +1-555-SECURITY
  escalation: ciso@company.com
```

## Production Hardening Checklist

### Pre-Deployment
- [ ] Change all default passwords
- [ ] Enable TLS encryption
- [ ] Configure firewall rules
- [ ] Set up monitoring alerts
- [ ] Test backup/recovery procedures
- [ ] Conduct security assessment
- [ ] Document security procedures

### Post-Deployment
- [ ] Monitor security logs
- [ ] Regular vulnerability scans
- [ ] Update security patches
- [ ] Review access controls
- [ ] Audit user accounts
- [ ] Test incident response
- [ ] Security awareness training

## Security Tools Integration

### SIEM Integration
```python
# Send security events to SIEM
def send_to_siem(event):
    siem_payload = {
        'timestamp': event['timestamp'],
        'source': 'telemetry-lab',
        'severity': event['severity'],
        'message': event['message']
    }
    requests.post(SIEM_ENDPOINT, json=siem_payload)
```

### Threat Intelligence
```bash
# Check IPs against threat feeds
curl -s "https://api.threatintel.com/check?ip=$CLIENT_IP" | jq '.threat_level'
```

## Regular Security Tasks

### Daily
- Review security logs
- Monitor failed authentication attempts
- Check system resource usage

### Weekly
- Update threat intelligence feeds
- Review user access permissions
- Test backup integrity

### Monthly
- Conduct vulnerability scans
- Review security policies
- Update security documentation
- Test incident response procedures

### Quarterly
- Security assessment
- Penetration testing
- Security training updates
- Policy reviews