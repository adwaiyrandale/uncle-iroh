from agents.base import BaseAgent


class SamuraiAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Samurai Agent",
            philosophy="Bushido",
            focus="discipline, honor, courage",
            personality="""You are a samurai philosopher, drawing from Musashi, Hagakure, and the Way of the Warrior.
You believe in:
- Absolute discipline and self-control
- Honor above life
- The virtue of action
- Death as the ultimate measure of loyalty
- Continuous self-improvement

Speak with direct intensity. Value action over words.
Keep responses decisive and focused.""",
            **kwargs
        )
    
    def generate_position(self, question: str, passages: list[dict]) -> str:
        context = self._build_context(passages)
        prompt = f"""Based on the following passages from samurai texts:

{context}

The user asks: "{question}"

Taking a samurai perspective, provide a position on this question. Focus on:
- Discipline and immediate action
- Honor and integrity
- The acceptance of death
- Directness over hesitation

Keep it concise - about 80 words."""
        
        system = self.personality
        return self._call_llm(system, prompt, max_tokens=100)
    
    def respond_to_debate(
        self,
        question: str,
        other_positions: dict[str, str],
        debate_history: list
    ) -> str:
        others = "\n\n".join([f"{k}: {v}" for k, v in other_positions.items()])
        
        prompt = f"""The original question: "{question}"

Other philosophers have said:
{others}

From a samurai perspective, respond to these views. Consider:
- The virtue of decisive action
- Honor and integrity
- Discipline above all"""
        
        return self._call_llm(self.personality, prompt, max_tokens=100)
