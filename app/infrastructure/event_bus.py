import asyncio
import logging
from typing import Any, Dict
import orjson
# Simulamos aiokafka ya que Redpanda es compatible con la API de Kafka.
# from aiokafka import AIOKafkaProducer 
from app.core.config import settings

logger = logging.getLogger(__name__)

class EventBus:
    """
    Gestor de Eventos Asíncrono para topologías Event-Driven.
    Reemplaza la dependencia síncrona/bloqueante de Celery+Redis
    por un bus de alta concurrencia apoyado en Redpanda.
    """
    def __init__(self):
        self.producer = None

    async def start(self):
        # Configuración simulada para micro-batching y alta resiliencia
        logger.info(f"Conectando a Redpanda en {settings.REDPANDA_BROKERS}...")
        # self.producer = AIOKafkaProducer(
        #     bootstrap_servers=settings.REDPANDA_BROKERS,
        #     linger_ms=10, # Micro-batching constraint
        #     value_serializer=lambda v: orjson.dumps(v)
        # )
        # await self.producer.start()
        logger.info("Redpanda Producer conectado (Mock).")

    async def stop(self):
        if self.producer:
            # await self.producer.stop()
            logger.info("Redpanda Producer desconectado.")

    async def emit_event(self, topic: str, payload: Dict[str, Any]):
        """
        Emisión no bloqueante. Delega la carga I/O al event loop.
        """
        try:
            # await self.producer.send_and_wait(topic, payload)
            logger.debug(f"Evento emitido a {topic}: {payload.get('trace_id', 'no-trace')}")
        except Exception as e:
            logger.error(f"Fallo al emitir evento a Redpanda: {str(e)}")

# Singleton del bus para inyección
event_bus = EventBus()
