from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from config import get_settings
from models.schemas import QueryRequest, QueryResponse
from services.embedder import Embedder
from services.synthesizer import Synthesizer
from services.memory import MemoryService

router = APIRouter(prefix="/api", tags=["query"])

embedder = Embedder()
synthesizer = Synthesizer()
memory_service = MemoryService()
settings = get_settings()


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    sources = embedder.search(request.question, top_k=settings.top_k_passages)
    
    conversation_id = request.conversation_id
    if conversation_id:
        history = memory_service.get_history(conversation_id)
        context_prompt = "\n".join([f"{m.role}: {m.content}" for m in history[-3:]])
        full_query = f"{context_prompt}\n\nUser: {request.question}"
    else:
        full_query = request.question
        conv = memory_service.create_conversation()
        conversation_id = conv.id
    
    answer, citations = synthesizer.synthesize(full_query, sources)
    
    memory_service.add_message(conversation_id, "user", request.question)
    memory_service.add_message(conversation_id, "assistant", answer)
    
    return QueryResponse(
        answer=answer,
        sources=citations,
        conversation_id=conversation_id
    )
