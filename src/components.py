import asyncio
from src.models import EventPayload
from src.signals import logger

class IoTTelemetrySensor:
    def __init__(self, dispatcher):
        self.dispatcher = dispatcher

    async def reading_loop(self):
        """Simula lecturas de un sensor térmico."""
        temperatures = [22.5, 24.1, 85.3, 23.0] # 85.3 disparará una alerta
        for temp in temperatures:
            await asyncio.sleep(0.5)
            logger.info(f"🌡️ [Sensor] Lectura registrada: {temp}°C")
            if temp > 80.0:
                await self.dispatcher.emit("on_threshold_reached", {"temperature": temp, "status": "CRITICAL"})

class NotificationSystem:
    async def send_slack_alert(self, payload: EventPayload):
        logger.info(f" [Notificaciones] ¡ALERTA ENVIADA! Detalles: {payload.data}")

class AuditLogger:
    async def log_to_file(self, payload: EventPayload):
        # Simulación de un suscriptor lento
        await asyncio.sleep(1.5)
        logger.info(f" [Audit Log] Guardado de forma persistente: {payload.data}")

class FaultyComponent:
    async def broken_callback(self, payload: EventPayload):
        """Componente diseñado para fallar y probar la resiliencia del sistema."""
        raise RuntimeError("Fallo catastrófico simulado en el componente de analítica.")