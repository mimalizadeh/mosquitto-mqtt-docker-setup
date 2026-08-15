import asyncio
import logging
from typing import Any
from aiomqtt import Client, MqttError
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)


class MessageSignal(BaseModel):
    message: str
    timestamp: int


class MqttInfrastructure:
    def __init__(self, broker_url: str, port: int, username: str, password: str, client_id: str,
                 clean_session: bool = False):
        self.broker_url = broker_url
        self.port = port
        self.username = username
        self.password = password
        self.client_id = client_id

        self._client = Client(
            hostname=self.broker_url,
            port=self.port,
            username=self.username,
            password=self.password,
            clean_session=clean_session,
            identifier=self.client_id
        )

    async def publish_signal(self, topic: str, signal: MessageSignal, qos: int = 1) -> None:
        payload = signal.model_dump_json()
        logger.info(f"Publishing signal to MQTT broker: {payload}")
        try:
            async with self._client:
                await self._client.publish(topic, payload=payload, qos=qos)
                logger.info(f"Published to {topic}: {payload}")
        except MqttError as e:
            logger.error(f"Failed to publish to MQTT broker: {e}")
            raise

    async def start_subscriber(self, topic: str, qos: int = 1) -> None:
        reconnect_interval = 3

        max_concurrent_tasks = 100
        semaphore = asyncio.Semaphore(max_concurrent_tasks)

        async def _bounded_process(msg: Any):
            async with semaphore:
                await self._process_message(msg)

        while True:
            try:
                async with self._client:
                    await self._client.subscribe(topic, qos=qos)
                    logger.info(f"Subscribed to {topic} with QoS {qos}")
                    async for message in self._client.messages:
                        asyncio.create_task(_bounded_process(message))

            except MqttError as error:
                logger.warning(f"MQTT connection lost: {error}. Reconnecting in {reconnect_interval}s...")
                await asyncio.sleep(reconnect_interval)
                reconnect_interval = min(reconnect_interval * 2, 60)  # Exponential backoff

    async def _process_message(self, message: Any) -> None:
        try:
            payload = message.payload.decode()
            data = MessageSignal.model_validate_json(payload)
            logger.info(f"Processed valid signal: {data.timestamp} -> {data.message} ")
        except ValidationError as e:
            logger.error(f"Invalid message format dropped: {e}")
        except Exception as e:
            logger.error(f"Failed to process message: {e}")
