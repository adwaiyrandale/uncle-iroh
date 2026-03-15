import re
from dataclasses import dataclass
from typing import Iterator


@dataclass
class Chunk:
    text: str
    chapter: str
    chunk_index: int


class Chunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def chunk_text(self, text: str, chapter_name: str) -> Iterator[Chunk]:
        text = self._clean_text(text)
        
        sentences = self._split_sentences(text)
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            if current_length + sentence_length > self.chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append(Chunk(
                    text=chunk_text,
                    chapter=chapter_name,
                    chunk_index=len(chunks)
                ))
                
                overlap_text = ' '.join(current_chunk)
                if len(overlap_text) > self.chunk_overlap:
                    overlap_text = overlap_text[-self.chunk_overlap:]
                
                current_chunk = [overlap_text, sentence]
                current_length = len(overlap_text) + len(sentence) + 1
            else:
                current_chunk.append(sentence)
                current_length += sentence_length + 1
        
        if current_chunk:
            chunks.append(Chunk(
                text=' '.join(current_chunk),
                chapter=chapter_name,
                chunk_index=len(chunks)
            ))
        
        return iter(chunks)
    
    def _clean_text(self, text: str) -> str:
        text = re.sub(r'\n+', '\n', text)
        text = re.sub(r' +', ' ', text)
        return text.strip()
    
    def _split_sentences(self, text: str) -> list[str]:
        sentence_endings = re.compile(r'(?<=[.!?])\s+')
        sentences = sentence_endings.split(text)
        
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
