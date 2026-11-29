import asyncio
import logging
from core.blackboard import Blackboard
from domain.agents.base_agent import BaseAgent

logger = logging.getLogger("agentswarm.runner")
class SwarmRunner:
    def __init__(self, blackboard: Blackboard, agent_registry: dict[str, BaseAgent]):
        self.blackboard = blackboard
        self.agent_registry = agent_registry  # {"researcher": ResearcherAgent(), ...}
    
    async def _run_worker(self) -> None:
        """Worker generico — reclama subtareas y usa el agente correcto."""
        while True:
            subtask = await self.blackboard.claim_subtask("worker")
            if subtask is None:
                break
            
            # usar el agente asignado por el coordinador
            agent_name = subtask["assigned_agent"] or "researcher"
            agent = self.agent_registry.get(agent_name, self.agent_registry["researcher"])
            
            try:
                result = await asyncio.get_event_loop().run_in_executor(
                    None, agent.run, subtask
                )
                await self.blackboard.complete_subtask(subtask["id"], result)
            except Exception as e:
                await self.blackboard.fail_subtask(subtask["id"], str(e))
    
    async def run(self, n_workers: int = 3) -> None:
        tasks = [self._run_worker() for _ in range(n_workers)]
        await asyncio.gather(*tasks)