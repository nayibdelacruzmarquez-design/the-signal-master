# The Signal Master: Arquitectura de Reactividad Desacoplada 🚀

Esta es la documentación técnica para el **Proyecto Integrador Final (Proyecto 4.3)** del Diplomado Java Full Stack en Axiti. El sistema implementa un motor de comunicación asíncrona basado en el patrón arquitectónico *Observer/Pub-Sub*, diseñado bajo una arquitectura de Aprendizaje Basado en Retos (CBL) y optimizado para evitar por completo el acoplamiento directo entre componentes de software en Python.

---

## Diagrama de Arquitectura y Flujo de Señales

El siguiente diagrama ilustra cómo viajan las señales a través del sistema de forma asíncrona y cómo se gestionan los niveles de prioridad y el aislamiento de fallas sin bloquear el hilo principal de ejecución ni acoplar los componentes emisores de los receptores.

```mermaid
graph TD
    subgraph Emisores [Capa de Emisión Desacoplada]
        Sensor[IoTTelemetrySensor]
    end

    subgraph Nucleo [Ecosistema Core: SignalManager]
        Dispatcher[🔌 SignalManager Dispatcher]
        DLQ[Dead Letter Queue]
    end

    subgraph Suscriptores [Receptores por Niveles de Prioridad]
        Notifier[NotificationSystem <br> Priority: 1]
        Broken[FaultyComponent <br> Priority: 1]
        Logger[AuditLogger <br> Priority: 5 / Lento]
    end

    %% Flujos de Comunicación
    Sensor -->|1. emit 'on_threshold_reached'| Dispatcher
    
    %% Ejecución por prioridades
    Dispatcher -->|2. Ejecución Concurrente P1| Notifier
    Dispatcher -->|2. Ejecución Concurrente P1| Broken
    
    %% Manejo de errores
    Broken -->|3. Captura de Excepción Catastrófica| DLQ
    
    %% Continuación de flujo por prioridad baja
    Dispatcher -->|4. Ejecución Secuencial P5| Logger

    classDef core fill:#2a3a4a,stroke:#3a5a7a,stroke-width:2px,color:#fff;
    classDef components fill:#1f2d3d,stroke:#2e3f51,stroke-width:1px,color:#bbb;
    class Dispatcher,DLQ core;
    class Sensor,Notifier,Broken,Logger components;
```
## Instalacion y despliegue
1. Clonar y configurar entorno visual
# Clonar el proyecto
git clone <url-de-tu-repositorio>
cd the_signal_master

# Crear el entorno virtual
python -m venv venv

# Activar el entorno virtual
# En Linux/macOS:
source venv/bin/activate
# En Windows (CMD):
venv\Scripts\activate
# En Windows (PowerShell):
.\venv\Scripts\Activate.ps1

2. Instalar dependencias
Instala las herramientas requeridas para la suite de pruebas unitarias y el formateo de código estándar PEP8:
```Bash
pip install -r requirements.txt
```
3. Ejecutar la simulación principal
Lanza el flujo de estrés asíncrono para observar las emisiones paralelas de señales, la simulación de latencia del logger y la captura automatizada en el DLQ:
```Bash
python main.py
```
3. Suit de pruebas unitarias (pytest)
El proyecto cuenta con una suite completa de pruebas unitarias automatizadas con pytest-asyncio que validan el ciclo de vida del patrón de eventos:
```Bash
python -m pytest -v
```