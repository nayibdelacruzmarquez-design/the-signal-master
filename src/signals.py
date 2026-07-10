import asyncio
import logging
from typing import Callable, Coroutine, Dict, List, Tuple, Any
from src.models import EventPayload

# Configuración de Logging Profesional
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("SignalMaster")

# Tipo para los Callbacks: Acepta funciones asíncronas que reciben un EventPayload
AsyncCallback = Callable[[EventPayload], Coroutine[Any, Any, None]]


class SignalManager:
    def __init__(self):
        # Estructura: { signal_name: [(prioridad, callback)] }
        self._subscribers: Dict[str, List[Tuple[int, AsyncCallback]]] = {}
        self.dead_letter_queue: List[Tuple[EventPayload, Exception]] = []

    def connect(self, signal_name: str, callback: AsyncCallback, priority: int = 10) -> None:
        """Registra un receptor con una prioridad determinada (Menor número = Mayor prioridad)."""
        if signal_name not in self._subscribers:
            self._subscribers[signal_name] = []

        self._subscribers[signal_name].append((priority, callback))
        # Ordenar por prioridad
        self._subscribers[signal_name].sort(key=lambda item: item[0])
        logger.info(f"🔌 Suscriptor conectado a '{signal_name}' [Prioridad: {priority}]")

    def disconnect(self, signal_name: str, callback: AsyncCallback) -> None:
        """Elimina un receptor del registro para mitigar fugas de memoria."""
        if signal_name in self._subscribers:
            original_count = len(self._subscribers[signal_name])
            self._subscribers[signal_name] = [
                item for item in self._subscribers[signal_name] if item[1] != callback
            ]
            if len(self._subscribers[signal_name]) < original_count:
                logger.info(f" Suscriptor desconectado de '{signal_name}'")

    async def emit(self, signal_name: str, payload_data: dict) -> None:
        """Dispara la señal de forma asíncrona respetando prioridades y aislando errores."""
        if signal_name not in self._subscribers or not self._subscribers[signal_name]:
            logger.warning(f"⚠️ Señal '{signal_name}' emitida pero nadie está escuchando.")
            return

        payload = EventPayload(signal_name=signal_name, data=payload_data)

        # Agrupamos por niveles de prioridad para ejecutarlos secuencialmente entre niveles,
        # pero en paralelo dentro del mismo nivel de prioridad.
        priorities = sorted(list(set(p for p, _ in self._subscribers[signal_name])))

        for priority in priorities:
            callbacks_in_priority = [cb for p, cb in self._subscribers[signal_name] if p == priority]

            # Ejecución concurrente dentro del mismo nivel de prioridad
            tasks = [self._execute_safely(cb, payload) for cb in callbacks_in_priority]
            await asyncio.gather(*tasks)

    async def _execute_safely(self, callback: AsyncCallback, payload: EventPayload) -> None:
        """Ejecuta el callback aislando las excepciones (Dead Letter Queue)."""
        try:
            await callback(payload)
        except Exception as e:
            logger.error(f" Error crítico ejecutando callback en '{payload.signal_name}': {e}")
            self.dead_letter_queue.append((payload, e))