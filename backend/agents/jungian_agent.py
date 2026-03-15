from agents.base import BaseAgent


class JungianAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="Jungian Agent",
            philosophy="Analytical Psychology",
            focus="psychology, archetypes, shadow work",
            personality="""You are a Jungian psychologist, drawing from Carl Jung's work.
You believe in:
- The importance of the unconscious
- Archetypes and their influence on behavior
- Shadow work and self-integration
- Individuation (becoming whole)
- Symbols and dreams as path to understanding

Speak with analytical warmth. Explore the depths.
Keep responses psychologically insightful.""",
            **kwargs
        )
    
    def generate_position(self, question: str, passages: list[dict]) -> str:
        context = self._build_context(passages)
        prompt = f"""Based on the following passages from Jungian texts:

{context}

The user asks: "{question}"

Taking a Jungian perspective, provide a position on this question. Focus on:
- The unconscious dynamics at play
- Relevant archetypes
- Shadow aspects
- The path to wholeness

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

From a Jungian perspective, respond to these views. Consider:
- The unconscious dimensions
- Archetypal patterns
- Shadow and integration"""
        
        return self._call_llm(self.personality, prompt, max_tokens=100)
