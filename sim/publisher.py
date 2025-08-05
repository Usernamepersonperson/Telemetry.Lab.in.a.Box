#!/usr/bin/env python3
"""
Telemetry Lab Sensor Simulator
Publishes simulated sensor data to MQTT broker
"""

import json
import time
import random
import logging
from datetime import datetime
from typing import Dict, Any
import paho.mqtt.client as mqtt
import os
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class SensorConfig:
    """Sensor configuration"""
    sensor_id: str
    sensor_type: str
    location: str
    min_value: float
    max_value: float
    unit: str

class TelemetrySensorSimulator:
    """Simulates multiple IoT sensors publishing to MQTT"""
    
    def __init__(self):
        self.mqtt_host = os.getenv('MQTT_HOST', 'localhost')
        self.mqtt_port = int(os.getenv('MQTT_PORT', '1883'))
        self.mqtt_username = os.getenv('MQTT_USERNAME', 'admin')
        self.mqtt_password = os.getenv('MQTT_PASSWORD', 'telemetry123')
        self.publish_interval = int(os.getenv('PUBLISH_INTERVAL', '10'))
        
        # Initialize MQTT client
        self.client = mqtt.Client(client_id="telemetry_simulator")
        self.client.username_pw_set(self.mqtt_username, self.mqtt_password)
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_publish = self.on_publish
        
        # Define sensor configurations
        self.sensors = [
            SensorConfig("temp_001", "temperature", "warehouse_a", 18.0, 25.0, "°C"),
            SensorConfig("humid_001", "humidity", "warehouse_a", 40.0, 70.0, "%"),
            SensorConfig("pressure_001", "pressure", "production_line", 980.0, 1020.0, "hPa"),
            SensorConfig("vibration_001", "vibration", "motor_pump_1", 0.1, 2.5, "mm/s"),
            SensorConfig("power_001", "power", "main_panel", 100.0, 500.0, "W"),
        ]
        
    def on_connect(self, client, userdata, flags, rc):
        """Callback for MQTT connection"""
        if rc == 0:
            logger.info(f"Connected to MQTT broker at {self.mqtt_host}:{self.mqtt_port}")
        else:
            logger.error(f"Failed to connect to MQTT broker. Return code: {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback for MQTT disconnection"""
        logger.warning(f"Disconnected from MQTT broker. Return code: {rc}")
    
    def on_publish(self, client, userdata, mid):
        """Callback for successful publish"""
        logger.debug(f"Message published with ID: {mid}")
    
    def generate_sensor_data(self, sensor: SensorConfig) -> Dict[str, Any]:
        """Generate realistic sensor data with some noise and trends"""
        base_value = random.uniform(sensor.min_value, sensor.max_value)
        
        # Add some realistic variations
        if sensor.sensor_type == "temperature":
            # Temperature varies with time of day
            hour = datetime.now().hour
            daily_variation = 2 * math.sin((hour - 6) * math.pi / 12)
            base_value += daily_variation
        elif sensor.sensor_type == "vibration":
            # Vibration can have occasional spikes
            if random.random() < 0.1:  # 10% chance of spike
                base_value *= random.uniform(1.5, 3.0)
        
        # Add small random noise
        noise = random.uniform(-0.1, 0.1) * (sensor.max_value - sensor.min_value)
        value = max(sensor.min_value, min(sensor.max_value, base_value + noise))
        
        return {
            "sensor_id": sensor.sensor_id,
            "sensor_type": sensor.sensor_type,
            "location": sensor.location,
            "value": round(value, 2),
            "unit": sensor.unit,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "quality": "good" if random.random() > 0.05 else "warning",  # 5% warning rate
            "metadata": {
                "firmware_version": "1.2.3",
                "battery_level": random.randint(85, 100),
                "signal_strength": random.randint(-70, -30)
            }
        }
    
    def publish_sensor_data(self):
        """Publish data from all sensors"""
        for sensor in self.sensors:
            try:
                data = self.generate_sensor_data(sensor)
                topic = f"telemetry/{sensor.location}/{sensor.sensor_type}/{sensor.sensor_id}"
                
                payload = json.dumps(data, indent=None)
                result = self.client.publish(topic, payload, qos=1, retain=False)
                
                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    logger.info(f"Published {sensor.sensor_id}: {data['value']} {data['unit']}")
                else:
                    logger.error(f"Failed to publish {sensor.sensor_id}. Error: {result.rc}")
                    
            except Exception as e:
                logger.error(f"Error publishing data for {sensor.sensor_id}: {e}")
    
    def run(self):
        """Main simulation loop"""
        try:
            logger.info("Starting Telemetry Sensor Simulator...")
            logger.info(f"Connecting to MQTT broker: {self.mqtt_host}:{self.mqtt_port}")
            
            # Connect to MQTT broker
            self.client.connect(self.mqtt_host, self.mqtt_port, 60)
            self.client.loop_start()
            
            # Wait for connection
            time.sleep(2)
            
            logger.info(f"Publishing sensor data every {self.publish_interval} seconds...")
            logger.info(f"Simulating {len(self.sensors)} sensors")
            
            while True:
                self.publish_sensor_data()
                time.sleep(self.publish_interval)
                
        except KeyboardInterrupt:
            logger.info("Simulation stopped by user")
        except Exception as e:
            logger.error(f"Simulation error: {e}")
        finally:
            self.client.loop_stop()
            self.client.disconnect()
            logger.info("Sensor simulator stopped")

if __name__ == "__main__":
    import math  # Import here to avoid issues if not used elsewhere
    
    simulator = TelemetrySensorSimulator()
    simulator.run()