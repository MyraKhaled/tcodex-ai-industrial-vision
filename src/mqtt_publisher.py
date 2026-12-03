import json
import time

import paho.mqtt.client as mqtt

BROKER_HOST = "broker.hivemq.com"
BROKER_PORT = 8883  # TLS (1883 = plain, often blocked)

# Kept fairly unique to avoid clashing with other users of the public
# broker. Change this if you want a private-looking topic namespace.
MQTT_TOPIC = "tcodex/amirakhaled/vision_system/status"

_client = None
_last_publish_time = 0
_publish_interval_seconds = 1.0  # avoid flooding the broker every frame


def get_client():
    """Creates (once) and returns an MQTT client. The connection is
    asynchronous with automatic reconnection, so a network problem never
    blocks or crashes the detection loop."""
    global _client
    if _client is None:
        _client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        _client.tls_set()  # uses the system CA certificates
        _client.on_connect = lambda c, u, f, rc, p=None: print(
            f"[MQTT] Connected to {BROKER_HOST}:{BROKER_PORT} (rc={rc}), "
            f"publishing to '{MQTT_TOPIC}'"
        )
        _client.on_disconnect = lambda *args: print("[MQTT] Disconnected, retrying...")
        _client.connect_async(BROKER_HOST, BROKER_PORT, keepalive=60)
        _client.loop_start()
    return _client


def publish_status(state: dict, force=False):
    """Publishes the given state dict as JSON, throttled to at most once
    per _publish_interval_seconds unless force=True."""
    global _last_publish_time

    now = time.time()
    if not force and (now - _last_publish_time) < _publish_interval_seconds:
        return

    try:
        client = get_client()
        payload = json.dumps(state)
        client.publish(MQTT_TOPIC, payload, qos=0)
    except Exception as e:
        print(f"[MQTT] Publish failed: {e}")
    _last_publish_time = now