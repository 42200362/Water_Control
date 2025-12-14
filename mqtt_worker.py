import json
import logging
import time

import paho.mqtt.client as mqtt
import requests

# ================== CONFIG ==================
# MQTT broker (Docker mosquitto local): localhost:1883
MQTT_HOST = "localhost"
MQTT_PORT = 1883

# Nếu broker có user/pass thì điền, không thì để None
MQTT_USERNAME = None
MQTT_PASSWORD = None

# Topic ESP32 publish
MQTT_TOPIC = "doctorx/devices/+/telemetry"

# Backend local FastAPI
INGEST_URL = "http://localhost:8000/ingest/telemetry"
# ===========================================

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def forward_to_backend(payload: dict):
    """
    payload ESP32 publish cần dạng:
    {
      "device_id": "ultra_01",
      "api_key": "...",
      "metric_type": "tank_distance_cm",
      "value": 12.3
    }
    """
    try:
        r = requests.post(INGEST_URL, json=payload, timeout=5)
        if r.status_code >= 400:
            logging.error("Backend %s: %s", r.status_code, r.text)
        else:
            logging.info("Forward OK -> backend %s", r.status_code)
    except Exception as e:
        logging.error("Call backend failed: %s", e)


def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        logging.info("Connected MQTT broker %s:%s", MQTT_HOST, MQTT_PORT)
        client.subscribe(MQTT_TOPIC)
        logging.info("Subscribed: %s", MQTT_TOPIC)
    else:
        logging.error("MQTT connect failed, reason_code=%s", reason_code)


def on_message(client, userdata, msg):
    try:
        text = msg.payload.decode("utf-8", errors="ignore").strip()
        data = json.loads(text)

        # Validate nhẹ
        for k in ("device_id", "api_key", "metric_type", "value"):
            if k not in data:
                logging.error("Missing key '%s' in payload: %s", k, text)
                return

        logging.info("MQTT %s -> %s", msg.topic, text)
        forward_to_backend(data)

    except json.JSONDecodeError:
        logging.error("Invalid JSON: %r", msg.payload)
    except Exception as e:
        logging.error("on_message error: %s", e)


def main():
    # Fix warning "Callback API version 1 is deprecated"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="doctorx_mqtt_ingestor")

    if MQTT_USERNAME and MQTT_PASSWORD:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

    client.on_connect = on_connect
    client.on_message = on_message

    logging.info("Connecting to MQTT broker %s:%s (NO TLS)...", MQTT_HOST, MQTT_PORT)
    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)

    client.loop_start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Stopping...")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
