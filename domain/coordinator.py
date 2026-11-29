from langchain_ollama import OllamaLLM
from domain.state import SwarmState, SubTask, SubTaskStatus
import json
import uuid
import logging


logger = logging.getLogger("agentswarm.coordinator")

def decompose_task(state: SwarmState) -> list[SubTask]:
    llm=OllamaLLM(model="llama3.2:latest")
    
    """Llama al LLM para dividir la tarea en subtareas."""
    prompt = f"""You are a task coordinator. Break down the following task into 3 specific subtasks.

Task: {state['task']}

Respond ONLY with a JSON array, no other text:
[
  {{"id": "subtask-001", "description": "specific subtask 1"}},
  {{"id": "subtask-002", "description": "specific subtask 2"}},
  {{"id": "subtask-003", "description": "specific subtask 3"}}
]"""
    
    try:
        response = llm.invoke(prompt)
        
        #print(f"DEBUG LLM response:\n{response}\n")
        
        # extraer JSON de la respuesta
        raw = response.strip()
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        
        parsed = json.loads(raw.encode("utf-8").decode('utf-8'))
        subtasks = []
        for item in parsed:
            subtask: SubTask = {
                "id": item["id"],
                "description": item["description"],
                "assigned_agent": None,
                "status": SubTaskStatus.PENDING,
                "result": None,
                "retries": 0,
                "error": None
            }
            subtasks.append(subtask)
        return subtasks
    except Exception as e:
        logger.error(f"Failed to decompose task: {e}")
        # fallback: crear subtareas genéricas
        return [
            {
                "id": f"subtask-00{i+1}",
                "description": f"Research part {i+1} of: {state['task']}",
                "assigned_agent": None,
                "status": SubTaskStatus.PENDING,
                "result": None,
                "retries": 0,
                "error": None
            }
            for i in range(3)
        ]

def assign_agent(subtask: SubTask) -> str:
    # 1. Intentar con keywords primero (rápido, gratis)
    desc = subtask["description"].lower()
    if any(w in desc for w in ["analiz", "evaluar", "comparar", "critic"]):
        return "analyst"
    if any(w in desc for w in ["sintetiz", "resumir", "consolidar", "reporte final"]):
        return "synthesizer"
    if any(w in desc for w in ["investigar", "research", "buscar", "datos", "hechos"]):
        return "researcher"
    
    # 2. Si no hay match → LLM decide (lento, flexible)
    llm = OllamaLLM(model="llama3.2")
    prompt = f"""Given this subtask, which agent type is best?
Subtask: {subtask['description']}
Available agents:
- researcher: finds facts and data
- analyst: analyzes and evaluates information  
- synthesizer: combines results into final report

Respond with ONLY one word (researcher, analyst, or synthesizer):"""
    
    result = llm.invoke(prompt)
    result=result.strip().lower()
    if result not in ["researcher", "analyst", "synthesizer"]:
        return "researcher"  # fallback seguro
    return result

MAX_RETRIES = 2

def handle_failures(state: SwarmState) -> list[SubTask]:
    """El coordinador revisa las subtareas fallidas y decide qué hacer."""
    to_retry = []
    
    for subtask in state["subtasks"]:
        if subtask["status"] == SubTaskStatus.FAILED:
            if subtask["retries"] < MAX_RETRIES:
                # reintentar — resetear estado
                subtask["status"] = SubTaskStatus.PENDING
                subtask["assigned_agent"] = assign_agent(subtask)
                subtask["error"] = None
                to_retry.append(subtask)
                logger.info(json.dumps({
                    "event": "subtask_retry",
                    "subtask_id": subtask["id"],
                    "retry_number": subtask["retries"]
                }))
            else:
                # demasiados reintentos — saltar
                subtask["status"] = SubTaskStatus.SKIPPED
                logger.warning(json.dumps({
                    "event": "subtask_skipped",
                    "subtask_id": subtask["id"],
                    "reason": "max_retries_exceeded"
                }))
    
    return to_retry