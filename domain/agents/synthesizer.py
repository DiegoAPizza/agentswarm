from domain.agents.base_agent import BaseAgent
from domain.state import SubTask

class SynthesizerAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="synthesizer")
    
    def _build_prompt(self, subtask: SubTask) -> str:
        return f"""You are a synthesis specialist.
        Synthesize all the following research and analysis into one cohesive final report.

All findings:
{subtask['description']}

Provide:
- Executive summary
- Key insights across all topics
- Conclusions and recommendations

Final Report:"""