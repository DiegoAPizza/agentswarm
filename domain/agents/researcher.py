from domain.agents.base_agent import BaseAgent
from domain.state import SubTask

class ResearcherAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="researcher")
    
    def _build_prompt(self, subtask: SubTask) -> str:
        return f"""You are a research specialist.
Research the following topic thoroughly and provide key facts and data.

Topic: {subtask['description']}

Provide:
- Key facts and statistics
- Current state and trends
- Important context

Research findings:"""