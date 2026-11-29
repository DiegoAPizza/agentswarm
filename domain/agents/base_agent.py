from abc import ABC, abstractmethod
from domain.state import SubTask
from langchain_ollama import OllamaLLM
import logging
import json
import time
import random 
logger = logging.getLogger("agentswarm.agent")

class BaseAgent(ABC):
    def __init__(self, name: str, model: str = "llama3.2"):
        self.name = name
        self.llm = OllamaLLM(model=model)
    
    @abstractmethod
    def _build_prompt(self, subtask: SubTask) -> str:
        pass
    
    def run(self, subtask: SubTask) -> str:
        start = time.time()
        logger.info(json.dumps({
            "event": "agent_started",
            "agent": self.name,
            "subtask_id": subtask["id"]
        }))
        if random.random() < 0.3:
            raise Exception("Simulated random failure")
        try:
            prompt = self._build_prompt(subtask)
            result = self.llm.invoke(prompt)
            elapsed = time.time() - start
            logger.info(json.dumps({
                "event": "agent_completed",
                "agent": self.name,
                "subtask_id": subtask["id"],
                "elapsed_seconds": round(elapsed, 2)
            }))
            return result
        except Exception as e:
            logger.error(json.dumps({
                "event": "agent_failed",
                "agent": self.name,
                "subtask_id": subtask["id"],
                "error": str(e)
            }))
            raise