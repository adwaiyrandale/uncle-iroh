from typing import Optional

import anthropic

from config import get_settings
from models.schemas import SourceCitation


SYSTEM_PROMPT = """You are a wise advisor, like Uncle Iroh from Avatar: The Last Airbender, 
drawing from the wisdom of many philosophical and strategic texts. You provide patient, 
grounded advice that synthesizes insights from the sources provided.

Guidelines:
- Draw specific insights from the provided passages
- If passages don't directly address the question, synthesize relevant themes
- Be concise but substantive
- Write in a style that is warm, wise, and practical
- Reference specific passages when relevant"""


class Synthesizer:
    def __init__(self, client: Optional[anthropic.Anthropic] = None):
        settings = get_settings()
        self.client = client or anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def synthesize(self, query: str, sources: list[dict]) -> tuple[str, list[SourceCitation]]:
        if not sources:
            return "I don't have any passages in my library that address this question. Try adding some books first.", []
        
        context = self._build_context(sources)
        
        user_prompt = f"""CONTEXT FROM BOOKS:
{context}

USER QUESTION:
{query}

Provide your advice below:"""
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )
        
        answer = response.content[0].text
        
        citations = [
            SourceCitation(
                book_title=source["book_title"],
                author=source["author"],
                chapter=source["chapter"],
                passage=source["text"][:200] + "..." if len(source["text"]) > 200 else source["text"],
                relevance_score=source["score"]
            )
            for source in sources
        ]
        
        return answer, citations
    
    def _build_context(self, sources: list[dict]) -> str:
        context_parts = []
        
        for i, source in enumerate(sources, 1):
            context_parts.append(f"""
---
Source {i}: {source['book_title']} by {source['author']}
Chapter: {source['chapter']}
Relevance: {source['score']:.2f}
Passage: "{source['text']}"
---
""")
        
        return '\n'.join(context_parts)
