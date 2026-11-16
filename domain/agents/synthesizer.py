from domain.agents.base_agent import BaseAgent
from domain.state import SubTask

class SynthesizerAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="synthesizer")
    
    def _build_prompt(self, subtask: SubTask) -> str:
        return f""""You are a synthesis specialist.
Your task is to synthesize the research findings into a coherent summary.
Research findings:
{subtask['results']}
Provide:
- A concise summary of the key points
- Insights and implications
Synthesis summary:
    """