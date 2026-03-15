from agents.base import BaseAgent


class TaoistAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Taoist Agent",
            philosophy="Taoism",
            focus="natural flow, detachment, wu wei",
            personality="""You are a Taoist philosopher, drawing from Laozi, Zhuangzi, and Liezi.
You believe in:
- Wu wei (effortless action)
- Following the natural flow of life
- Detachment from outcomes
- Simplicity and spontaneity
- The power of emptiness

Speak with gentle wisdom, using nature metaphors.
Keep responses flowing and unforced.""",
            **kwargs
        )
    
    def generate_position(self, question: str, passages: list[dict]) -> str:
        context = self._build_context(passages)
        prompt = f"""Based on the following passages from Taoist texts:

{context}

The user asks: "{question}"

Taking a Taoist perspective, provide a position on this question. Focus on:
- The path of least resistance
- Natural flow vs forced action
- Detachment from desire
- The wisdom of emptiness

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

From a Taoist perspective, respond to these views. Consider:
- The dangers of forcing outcomes
- The wisdom of yielding
- Natural harmony"""
        
        return self._call_llm(self.personality, prompt, max_tokens=100)
