import logging
import uuid

from mqtt_client import MqttInfrastructure

logging.basicConfig(level=logging.DEBUG)

async def main():
    mqtt_pub = MqttInfrastructure(
        broker_url="localhost",
        port=1883,
        username="admin",
        password="admin",
        client_id=f"iot_publisher_{uuid.uuid4().hex[:8]}",
        clean_session=False
    )
    await mqtt_pub.start_subscriber("iot/message", qos=1)
if __name__ == "__main__":
    import asyncio
    asyncio.run(main())