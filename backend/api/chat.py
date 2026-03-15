from fastapi import APIRouter, HTTPException
from typing import Optional

from models.schemas import Conversation, Message
from services.memory import MemoryService

router = APIRouter(prefix="/api/chat", tags=["chat"])

memory_service = MemoryService()


@router.post("", response_model=Conversation)
async def create_conversation():
    conv = memory_service.create_conversation()
    return conv


@router.get("/history", response_model=list[Conversation])
async def get_conversations():
    pass


@router.get("/history/{conversation_id}", response_model=Conversation)
async def get_conversation(conversation_id: str):
    conv = memory_service.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv


@router.delete("/history/{conversation_id}")
async def clear_conversation(conversation_id: str):
    success = memory_service.clear_history(conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"status": "cleared"}
