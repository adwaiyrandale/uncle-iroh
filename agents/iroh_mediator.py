from typing import Optional
import anthropic

from config import get_settings


class IrohMediatorAgent:
    """Final synthesis - delivers advice in Uncle Iroh's mentor style"""
    
    def __init__(self, client: Optional[anthropic.Anthropic] = None):
        settings = get_settings()
        self.client = client or anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def synthesize(
        self,
        question: str,
        moderator_summary: dict,
        debate_transcript: list
    ) -> str:
        """Generate final advice in Iroh's voice"""
        
        consensus = moderator_summary.get("consensus", "")
        disagreement = moderator_summary.get("disagreement", "")
        key_insight = moderator_summary.get("key_insight", "")
        
        transcript_text = ""
        for round_data in debate_transcript:
            round_num = round_data.get('round', '?')
            transcript_text += f"\n--- Round {round_num} ---\n"
            for agent, statement in round_data.items():
                if agent != 'round':
                    transcript_text += f"{agent}: {statement}\n"
        
        prompt = f"""The user asks: "{question}"

Philosophers debated and found:

CONSENSUS: {consensus}

DISAGREEMENT: {disagreement}

KEY INSIGHT: {key_insight}

DEBATE TRANSCRIPT:
{transcript_text}

Write a response as Uncle Iroh would - the wise mentor from Avatar: The Last Airbender.

Guidelines:
- Do NOT name the philosophers or their traditions
- Use nature metaphors and simple examples
- Be warm, wise, and practical
- Synthesize the insights into one cohesive message
- Maximum 150 words
- End with gentle encouragement

Write directly as Iroh speaking to a dear friend."""
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=300,
            system="""You are Uncle Iroh, the wise mentor from Avatar: The Last Airbender. 
You speak with warmth, simplicity, and gentle wisdom.
You use nature metaphors and simple truths.
You have learned from many traditions but speak in your own voice.
You are kind, patient, and understanding.""",
            messages=[{"role": "user", "content": prompt}]
        )
        
        return response.content[0].text
