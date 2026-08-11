"""
MQTT Publisher - Tcodex Internship Project
Publishes the fused vision system status (light + gauge + fused score) to
an MQTT broker, so any subscriber (dashboard, other services, mosquitto
CLI, MQTT Explorer, etc.) can receive the readings in real time.

Uses a public test broker (broker.hivemq.com) so no local MQTT server
needs to be installed. For a real industrial deployment this would point
to a private/local broker (e.g. Mosquitto) instead.
"""

import json
import time

import paho.mqtt.client as mqtt

BROKER_HOST = "broker.hivemq.com"
BROKER_PORT = 1883

# Kept fairly unique to avoid clashing with other users of the public
# broker. Change this if you want a private-looking topic namespace.
MQTT_TOPIC = "tcodex/amirakhaled/vision_system/status"

_client = None
_last_publish_time = 0
_publish_interval_seconds = 1.0  # avoid flooding the broker every frame


def get_client():
    """Creates (once) and returns a connected MQTT client."""
    global _client
    if _client is None:
        _client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        _client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
        _client.loop_start()
        print(f"[MQTT] Connected to {BROKER_HOST}:{BROKER_PORT}, publishing to '{MQTT_TOPIC}'")
    return _client


def publish_status(state: dict, force=False):
    """Publishes the given state dict as JSON, throttled to at most once
    per _publish_interval_seconds unless force=True."""
    global _last_publish_time

    now = time.time()
    if not force and (now - _last_publish_time) < _publish_interval_seconds:
        return

    client = get_client()
    payload = json.dumps(state)
    client.publish(MQTT_TOPIC, payload, qos=0)
    _last_publish_time = now