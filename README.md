🐝 AgentSwarm: Orquestación de Agentes Autónomos en Paralelo
Un framework de orquestación multi-agente construido sobre asyncio, diseñado para dividir tareas complejas, ejecutarlas en paralelo y sintetizar resultados de forma resiliente.

📖 Descripción General
AgentSwarm es un sistema de enjambre (swarm) de agentes de IA que coordina la ejecución concurrente de múltiples tareas. A diferencia de los flujos secuenciales tradicionales, este proyecto implementa un Coordinador central que descompone un objetivo principal en subtareas independientes, las distribuye dinámicamente entre agentes especializados y supervisa su ejecución en paralelo.

El sistema está diseñado para ser tolerante a fallos: si un agente falla, el coordinador detecta el error y reintenta automáticamente la subtarea, garantizando que el flujo de trabajo no se detenga.

✨ Características Principales
⚡ Ejecución Asíncrona y Paralela: Utiliza asyncio para ejecutar múltiples agentes simultáneamente, reduciendo drásticamente los tiempos de respuesta (de ~60s secuenciales a ~20s en paralelo).

🧠 Descomposición Dinámica: El coordinador analiza la tarea principal y genera subtareas atómicas con instrucciones claras.

🔀 Handoff Dinámico (Asignación de Agentes): Las subtareas se asignan basándose en palabras clave y, si es necesario, con un fallback a un LLM para determinar el agente más adecuado (ej. researcher, analyst, synthesizer).

🛡️ Resiliencia con Reintentos Automáticos: El coordinador monitorea el estado de cada subtarea. Si una falla, la marca para reintento en la siguiente ronda (con un límite de reintentos configurable).

🔒 Blackboard con Locks (Evita Race Conditions): Un espacio de memoria compartida donde los agentes depositan sus resultados. Se utilizan locks por subtarea para evitar condiciones de carrera cuando múltiples agentes escriben concurrentemente.

📊 Trazabilidad y Logging: Cada ejecución genera un trace_id y logs estructurados para facilitar el debugging y la observabilidad del enjambre.

🏗️ Arquitectura del Sistema
El flujo de ejecución sigue un patrón de Orquestador-Trabajador (Orchestrator-Worker) con una pizarra compartida:

Descomposición: El Coordinator recibe la tarea global y la divide en un arreglo de SubTask.

Asignación: Cada subtarea se asigna a un agente específico (researcher, analyst, synthesizer) mediante el assign_agent.

Blackboard: Se inicializa el Blackboard con las subtareas pendientes.

Ejecución Concurrente: El SwarmRunner lanza los agentes en paralelo usando asyncio.gather. Cada agente procesa su subtarea y escribe el resultado en el Blackboard (protegido por locks).

Supervisión y Reintentos: El Coordinator revisa el estado (SwarmStatus). Si hay subtareas fallidas, se reintentan en la siguiente ronda.

Síntesis Final: Una vez completadas todas las subtareas, se invoca al SynthesizerAgent para consolidar todos los resultados del Blackboard en un informe final coherente.

🚀 Guía de Inicio
Requisitos Previos
Python 3.10+ (debido al uso intensivo de asyncio y tipado moderno).

Gestor de paquetes uv (recomendado) o pip.

Instalación
Clona el repositorio:

bash
git clone https://github.com/DiegoAPizza/agentswarm.git
cd agentswarm
Crea un entorno virtual e instala las dependencias (si usas uv):

bash
uv venv --python 3.12
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
Ejecución
El punto de entrada principal se encuentra en main.py. Para ejecutar el enjambre con la tarea de ejemplo predefinida:

bash
python main.py
Verás en la consola cómo el coordinador divide la tarea, los agentes trabajan en paralelo y, finalmente, se imprime el informe sintetizado.

📂 Estructura del Proyecto
text
agentswarm/
├── core/
│   ├── blackboard.py      # Gestión de memoria compartida y locks
│   ├── swarm_runner.py    # Orquestador de ejecución paralela
│   └── logging_config.py  # Configuración de logs
├── domain/
│   ├── coordinator.py     # Lógica de descomposición, asignación y reintentos
│   ├── state.py           # Definición de estados, dataclasses y enums (SwarmState, SubTask)
│   └── agents/
│       ├── researcher.py  # Agente especializado en investigación
│       ├── analyst.py     # Agente especializado en análisis
│       └── synthesizer.py # Agente especializado en síntesis final
├── logs/                  # Directorio de salida para logs
├── main.py                # Punto de entrada y configuración del Swarm
└── requirements.txt
🛠️ Stack Tecnológico
Lenguaje: Python 3.12+

Concurrencia: asyncio (nativo de Python)

Patrones de Diseño: Blackboard, Orchestrator-Worker, Producer-Consumer (con locks)

Testing: (Si aplica, mencionar pytest o similar)

📈 Rendimiento
Gracias a la ejecución paralela y al patrón de handoff eficiente, el sistema reduce los cuellos de botella típicos de los agentes secuenciales. Las pruebas internas muestran una mejora de rendimiento de ~3x (de 60s a 20s) en tareas de múltiples pasos.

🤝 Contribuciones
Las contribuciones son bienvenidas. Si deseas agregar un nuevo agente especializado (ej. coder, critic) o mejorar el sistema de locks, por favor abre un Pull Request o una Issue.

📄 Licencia
Este proyecto está bajo la Licencia MIT. Consulta el archivo LICENSE para más detalles.
