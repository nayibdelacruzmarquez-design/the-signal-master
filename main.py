import asyncio
from src.signals import SignalManager
from src.components import IoTTelemetrySensor, NotificationSystem, AuditLogger, FaultyComponent


async def main():
    print("---  INICIANDO ECOSYSTEM: THE SIGNAL MASTER  ---")
    dispatcher = SignalManager()

    # Instanciar componentes
    sensor = IoTTelemetrySensor(dispatcher)
    notifier = NotificationSystem()
    logger_component = AuditLogger()
    broken_component = FaultyComponent()

    # Conectar suscriptores con diferentes prioridades
    dispatcher.connect("on_threshold_reached", notifier.send_slack_alert, priority=1)
    dispatcher.connect("on_threshold_reached", logger_component.log_to_file, priority=5)  # Lento
    dispatcher.connect("on_threshold_reached", broken_component.broken_callback, priority=1)  # Falla

    # Iniciar la tarea del sensor
    await sensor.reading_loop()

    # Esperar un momento para asegurar que las tareas asíncronas termina de procesarse
    await asyncio.sleep(2)

    print("\n--- REPORTE DE RESILIENCIA (Dead Letter Queue) ---")
    print(f"Total de señales fallidas capturadas: {len(dispatcher.dead_letter_queue)}")
    for payload, error in dispatcher.dead_letter_queue:
        print(f" -> Señal: {payload.signal_name} | Error: {type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(main())