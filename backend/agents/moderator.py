from typing import Optional
import anthropic

from config import get_settings


class ModeratorAgent:
    """Analyzes debate results, identifies consensus and disagreements"""
    
    def __init__(self, client: Optional[anthropic.Anthropic] = None):
        settings = get_settings()
        self.client = client or anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def summarize_debate(
        self,
        question: str,
        positions: dict[str, str],
        debate_history: list
    ) -> dict:
        """Analyze debate and extract key insights"""
        
        positions_text = "\n\n".join([
            f"{agent}: {pos}" for agent, pos in positions.items()
        ])
        
        history_text = ""
        if debate_history:
            for round_data in debate_history:
                history_text += f"\nRound {round_data.get('round', '?')}:\n"
                for agent, statement in round_data.items():
                    if agent != 'round':
                        history_text += f"  {agent}: {statement}\n"
        
        prompt = f"""You are a moderator analyzing a philosophical debate.

ORIGINAL QUESTION: "{question}"

INITIAL POSITIONS:
{positions_text}

DEBATE HISTORY:
{history_text}

Analyze this debate and provide a JSON response with:
{{
    "consensus": "What points did philosophers agree on?",
    "disagreement": "What were the main points of contention?",
    "key_insight": "What is the most important insight from this debate?"
}}

Respond ONLY with valid JSON."""
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            system="You are a fair moderator analyzing philosophical debates. Extract key insights, consensus points, and disagreements. Respond only in JSON.",
            messages=[{"role": "user", "content": prompt}]
        )
        
        import json
        import re
        
        content = response.content[0].text
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        
        if json_match:
            return json.loads(json_match.group())
        
        return {
            "consensus": "Various perspectives were offered",
            "disagreement": "Different philosophical approaches were taken",
            "key_insight": "The debate revealed multiple valid viewpoints"
        }
