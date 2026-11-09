from typing import TypedDict, List, Optional
from enum import Enum

class SubTaskStatus(Enum):
    PENDING    = "pending"      # esperando ser asignada
    IN_PROGRESS = "in_progress" # un agente la está ejecutando
    COMPLETED  = "completed"    # terminada con resultado
    FAILED     = "failed"       # falló, puede reintentarse
    SKIPPED    = "skipped"      # saltada por el coordinador

class SubTask(TypedDict):
    id: str                     # "subtask-001"
    description: str            # "Investigar IA en salud"
    assigned_agent: Optional[str]  # qué agente la tiene
    status: SubTaskStatus
    result: Optional[str]       # output del agente
    retries: int                # cuántas veces se reintentó
    error: Optional[str]        # mensaje de error si falló
    
class SwarmStatus(Enum):
    INITIALIZING = "initializing"
    RUNNING      = "running"
    SYNTHESIZING = "synthesizing"
    COMPLETED    = "completed"
    FAILED       = "failed"
    
class SwarmState(TypedDict):
    task: str                      # tarea original del usuario
    subtasks: List[SubTask]        # generadas por el coordinador
    agents: List[str]              # nombres de agentes disponibles
    final_report: Optional[str]    # output del sintetizador
    status: SwarmStatus            # estado global del swarm
    trace_id: str                  # para observabilidad
    errors: List[str]              # errores globales