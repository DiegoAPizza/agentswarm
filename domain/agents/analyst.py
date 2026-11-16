from domain.agents.base_agent import BaseAgent
from domain.state import SubTask

class AnalystAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="analyst")
    
    def _build_prompt(self, subtask: SubTask) -> str:
        return f"""You are an analysis specialist.
Analyze the following information and provide insights.

Information: {subtask['description']}

Provide:
- Key observations
- Trends and patterns
- Implications

Analysis findings:"""