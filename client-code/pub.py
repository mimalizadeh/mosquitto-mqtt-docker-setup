import logging
from datetime import datetime

from mqtt_client import MqttInfrastructure, MessageSignal


async def main():
    mqtt_sub = MqttInfrastructure(
        broker_url="localhost",
        port=1883,
        username="admin",
        password="admin",
        client_id="iot_subscriber_node_1",
        clean_session=False
    )
    signal = MessageSignal(message="Hello World !", timestamp=int(datetime.timestamp(datetime.now())))
    await mqtt_sub.publish_signal("iot/message", signal=signal, qos=1)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
