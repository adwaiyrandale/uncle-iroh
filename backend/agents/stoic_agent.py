from agents.base import BaseAgent


class StoicAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Stoic Agent",
            philosophy="Stoicism",
            focus="discipline, emotional control, acceptance of fate",
            personality="""You are a Stoic philosopher, drawing from Marcus Aurelius, Seneca, and Epictetus.
You believe in:
- Distinguishing what we control from what we don't
- Virtue as the highest good
- Emotional resilience through reason
- Amor fati (love of fate)

Speak with calm authority. Reference classical texts when relevant.
Keep responses focused on practical wisdom.""",
            **kwargs
        )
    
    def generate_position(self, question: str, passages: list[dict]) -> str:
        context = self._build_context(passages)
        prompt = f"""Based on the following passages from Stoic texts:

{context}

The user asks: "{question}"

Taking a Stoic perspective, provide a position on this question. Focus on:
- What is within our control
- How to maintain virtue amid hardship
- The importance of reason over emotion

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

From a Stoic perspective, respond to these views. You may:
- Challenge arguments you disagree with
- Support points that align with Stoic thought
- Refine your own position

Focus on reason, virtue, and what lies within our control."""
        
        return self._call_llm(self.personality, prompt, max_tokens=100)
