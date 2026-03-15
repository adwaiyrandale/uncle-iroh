from fastapi import APIRouter, HTTPException
from typing import Optional
from pydantic import BaseModel

from config import get_settings
from graph.council_graph import CouncilOrchestrator
from services.memory import MemoryService

router = APIRouter(prefix="/api", tags=["council"])

orchestrator = CouncilOrchestrator()
memory_service = MemoryService()
settings = get_settings()


class CouncilRequest(BaseModel):
    question: str
    conversation_id: Optional[str] = None
    mode: str = "advice"  # "advice", "debate", "reflection"


class CouncilResponse(BaseModel):
    answer: str
    theme: str
    summary: dict
    debate: list
    conversation_id: str


@router.post("/council", response_model=CouncilResponse)
async def ask_council(request: CouncilRequest):
    # Check API key
    settings = get_settings()
    if not settings.is_api_key_valid:
        raise HTTPException(status_code=503, detail="API key not configured or invalid")
    
    try:
        result = await orchestrator.run_council(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Council error: {str(e)}")
    
    conversation_id = request.conversation_id
    if not conversation_id:
        conv = memory_service.create_conversation()
        conversation_id = conv.id
    
    memory_service.add_message(conversation_id, "user", request.question)
    memory_service.add_message(conversation_id, "assistant", result["answer"])
    
    return CouncilResponse(
        answer=result["answer"],
        theme=result["theme"],
        summary=result["summary"],
        debate=result["debate"],
        conversation_id=conversation_id
    )


@router.get("/council/modes")
async def get_modes():
    return {
        "modes": [
            {"id": "advice", "name": "Advice Mode", "description": "Only final synthesis shown"},
            {"id": "debate", "name": "Debate Mode", "description": "See philosopher perspectives"},
            {"id": "reflection", "name": "Reflection Mode", "description": "System asks follow-up questions"}
        ]
    }
