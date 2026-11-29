import asyncio
import logging
import json
from typing import Optional
from domain.state import SwarmState, SubTask, SubTaskStatus, SwarmStatus

logger = logging.getLogger("agentswarm.blackboard")

class Blackboard:
    def __init__(self, state: SwarmState):
        self.state = state
        self._lock = asyncio.Lock()  # lock global para modificar la lista
        self._subtask_locks: dict[str, asyncio.Lock] = {}
    
    async def add_subtasks(self, subtasks: list[SubTask]) -> None:
        async with self._lock:
            self.state["subtasks"] = subtasks
            # crear un lock por cada subtarea
            for st in subtasks:
                self._subtask_locks[st["id"]] = asyncio.Lock()
    
    async def claim_subtask(self, agent_name: str) -> Optional[SubTask]:
        async with self._lock:
            for subtask in self.state["subtasks"]:
                if subtask["status"] == SubTaskStatus.PENDING:
                    subtask["status"] = SubTaskStatus.IN_PROGRESS
                    # only assign if it doesn't have an agent
                    if not subtask["assigned_agent"]:
                        subtask["assigned_agent"] = agent_name
                    return subtask
        return None
    
    async def complete_subtask(self, subtask_id: str, result: str) -> None:
        async with self._subtask_locks[subtask_id]:
            for subtask in self.state["subtasks"]:
                if subtask["id"] == subtask_id:
                    subtask["status"] = SubTaskStatus.COMPLETED
                    subtask["result"] = result
                    logger.info(json.dumps({
                        "event": "subtask_completed",
                        "subtask_id": subtask_id
                    }))
                    break
    
    async def fail_subtask(self, subtask_id: str, error: str) -> None:
        async with self._subtask_locks[subtask_id]:
            for subtask in self.state["subtasks"]:
                if subtask["id"] == subtask_id:
                    subtask["status"] = SubTaskStatus.FAILED
                    subtask["error"] = error
                    subtask["retries"] += 1
                    break
    
    def all_completed(self) -> bool:
        return all(
            st["status"] in (SubTaskStatus.COMPLETED, SubTaskStatus.SKIPPED, SubTaskStatus.FAILED)
            for st in self.state["subtasks"]
        )
    
    def get_all_results(self) -> str:
        results = []
        for st in self.state["subtasks"]:
            if st["result"]:
                results.append(f"=== {st['description']} ===\n{st['result']}")
        return "\n\n".join(results)