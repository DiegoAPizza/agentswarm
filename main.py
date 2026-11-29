import asyncio
from domain.coordinator import decompose_task
from domain.state import SwarmState, SwarmStatus, SubTask, SubTaskStatus
from domain.agents.researcher import ResearcherAgent
from core.blackboard import Blackboard
from core.swarm_runner import SwarmRunner
from core.logging_config import setup_logging
from domain.coordinator import decompose_task, assign_agent,handle_failures,MAX_RETRIES
from domain.agents.researcher import ResearcherAgent
from domain.agents.analyst import AnalystAgent
from domain.agents.synthesizer import SynthesizerAgent

async def main():
    # ... estado igual que antes ...
    setup_logging()
        
    state: SwarmState = {
            "task": "Analizá el impacto de la IA en salud, educación y finanzas",
            "subtasks": [],
            "agents": ["researcher"],
            "final_report": None,
            "status": SwarmStatus.RUNNING,
            "trace_id": "swarm-001",
            "errors": []
        }
    
    subtasks = decompose_task(state)
    for subtask in subtasks:
        subtask["assigned_agent"] = assign_agent(subtask)
    
    blackboard = Blackboard(state)
    await blackboard.add_subtasks(subtasks)
    
    agent_registry = {
        "researcher": ResearcherAgent(),
        "analyst": AnalystAgent(),
        "synthesizer": SynthesizerAgent()
    }
    
    # 2. Loop con retry — el coordinador supervisa
    max_rounds = MAX_RETRIES + 1
    for round_num in range(max_rounds):
        print(f"\n=== Round {round_num + 1} ===")
        
        runner = SwarmRunner(blackboard=blackboard, agent_registry=agent_registry)
        await runner.run(n_workers=3)
        
        # coordinador revisa fallos
        to_retry = handle_failures(state)
        
        if not to_retry:
            break  # nada que reintentar
        
        print(f"Reintentando {len(to_retry)} subtareas...")
    
    # 3. Resultados finales
    for st in state["subtasks"]:
        print(f"\n{st['id']} [{st['status'].value}] → {st['assigned_agent']}")
        if st["error"]:
            print(f"Error: {st['error']}")
        print(f"{st['result'][:150] if st['result'] else 'None'}...")
    # 4. Fase de síntesis
    print("\n=== SÍNTESIS FINAL ===")
    state["status"] = SwarmStatus.SYNTHESIZING
    
    all_results = blackboard.get_all_results()
    
    # crear una subtarea especial para el sintetizador
    synthesis_subtask: SubTask = {
        "id": "subtask-synthesis",
        "description": all_results,  # todos los resultados como input
        "assigned_agent": "synthesizer",
        "status": SubTaskStatus.PENDING,
        "result": None,
        "retries": 0,
        "error": None
    }
    
    synthesizer = SynthesizerAgent()
    final_report = synthesizer.run(synthesis_subtask)
    
    state["final_report"] = final_report
    state["status"] = SwarmStatus.COMPLETED
    
    print(final_report)
    print(f"\n=== SWARM COMPLETADO ===")
    print(f"Status: {state['status'].value}")
    print(f"Subtareas: {len(state['subtasks'])} completadas")
if __name__ == "__main__":
    asyncio.run(main())