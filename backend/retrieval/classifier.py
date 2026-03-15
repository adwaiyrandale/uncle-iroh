from typing import Optional
import anthropic

from config import get_settings


THEMES = {
    "relationships": {"stoic": 0.3, "taoist": 0.3, "samurai": 0.1, "existential": 0.2, "jungian": 0.3},
    "discipline": {"stoic": 0.4, "taoist": 0.1, "samurai": 0.4, "existential": 0.1, "jungian": 0.1},
    "purpose": {"stoic": 0.2, "taoist": 0.2, "samurai": 0.1, "existential": 0.4, "jungian": 0.3},
    "fear": {"stoic": 0.4, "taoist": 0.2, "samurai": 0.2, "existential": 0.2, "jungian": 0.2},
    "anger": {"stoic": 0.4, "taoist": 0.2, "samurai": 0.2, "existential": 0.1, "jungian": 0.2},
    "failure": {"stoic": 0.3, "taoist": 0.2, "samurai": 0.3, "existential": 0.2, "jungian": 0.2},
    "default": {"stoic": 0.25, "taoist": 0.25, "samurai": 0.2, "existential": 0.15, "jungian": 0.15}
}


class ThemeClassifier:
    """Classifies user questions into themes"""
    
    def __init__(self, client: Optional[anthropic.Anthropic] = None):
        settings = get_settings()
        self.client = client or anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def classify(self, question: str) -> tuple[str, dict]:
        """Classify question into theme and return weights"""
        
        prompt = f"""Classify this question into one of these themes:
- relationships
- discipline
- purpose
- fear
- anger
- failure

Or if none fit, respond with "default".

Question: "{question}"

Respond with ONLY the theme name, nothing else."""
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=20,
            system="You classify questions into themes.",
            messages=[{"role": "user", "content": prompt}]
        )
        
        theme = response.content[0].text.strip().lower()
        
        if theme not in THEMES:
            theme = "default"
        
        return theme, THEMES[theme]
