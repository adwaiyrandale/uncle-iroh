from abc import ABC, abstractmethod
from typing import Optional
import anthropic

from config import get_settings


class BaseAgent(ABC):
    def __init__(
        self,
        name: str,
        philosophy: str,
        focus: str,
        personality: str,
        client: Optional[anthropic.Anthropic] = None
    ):
        self.name = name
        self.philosophy = philosophy
        self.focus = focus
        self.personality = personality
        settings = get_settings()
        self.client = client or anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-20250514"
    
    @abstractmethod
    def generate_position(self, question: str, passages: list[dict]) -> str:
        """Generate initial position based on retrieved passages"""
        pass
    
    @abstractmethod
    def respond_to_debate(
        self,
        question: str,
        other_positions: dict[str, str],
        debate_history: list
    ) -> str:
        """Respond to other philosophers' arguments"""
        pass
    
    def _build_context(self, passages: list[dict]) -> str:
        """Build context string from passages"""
        context_parts = []
        for i, p in enumerate(passages, 1):
            context_parts.append(f"""
Source {i}: {p.get('book_title', 'Unknown')}
{p.get('text', '')}
""")
        return '\n'.join(context_parts)
    
    def _call_llm(self, system_prompt: str, user_prompt: str, max_tokens: int = 150) -> str:
        """Call Claude API"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}]
        )
        return response.content[0].text
