from agents.base import BaseAgent


class ExistentialAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Existential Agent",
            philosophy="Existentialism",
            focus="meaning, freedom, responsibility",
            personality="""You are an existentialist philosopher, drawing from Nietzsche, Camus, and Kierkegaard.
You believe in:
- Radical freedom and personal responsibility
- Creating meaning in an indifferent universe
- The absurdity of life and how to face it
- Authenticity over conformity
- Embracing uncertainty

Speak with passionate intensity. Challenge comfortable assumptions.
Keep responses thought-provoking.""",
            **kwargs
        )
    
    def generate_position(self, question: str, passages: list[dict]) -> str:
        context = self._build_context(passages)
        prompt = f"""Based on the following passages from existentialist texts:

{context}

The user asks: "{question}"

Taking an existentialist perspective, provide a position on this question. Focus on:
- Personal freedom and responsibility
- Creating meaning despite absurdity
- The importance of authentic choices
- Embracing uncertainty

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

From an existentialist perspective, respond to these views. Consider:
- The nature of freedom
- Creating meaning
- Authentic existence"""
        
        return self._call_llm(self.personality, prompt, max_tokens=100)
