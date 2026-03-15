import json
import uuid
from datetime import datetime
from typing import Optional

import redis

from config import get_settings
from models.schemas import Message, Conversation


class MemoryService:
    def __init__(self, redis_client: Optional[redis.Redis] = None):
        settings = get_settings()
        self.redis = redis_client or redis.from_url(settings.redis_url)
        self.max_history = settings.max_history_messages
    
    def create_conversation(self) -> Conversation:
        conv_id = str(uuid.uuid4())
        conversation = Conversation(
            id=conv_id,
            messages=[],
            created_at=datetime.utcnow()
        )
        self._save_conversation(conversation)
        return conversation
    
    def get_conversation(self, conv_id: str) -> Optional[Conversation]:
        data = self.redis.get(f"conversation:{conv_id}")
        if not data:
            return None
        
        conv_dict = json.loads(data)
        conv_dict["created_at"] = datetime.fromisoformat(conv_dict["created_at"])
        
        return Conversation(**conv_dict)
    
    def add_message(self, conv_id: str, role: str, content: str) -> Message:
        message = Message(role=role, content=content)
        
        conversation = self.get_conversation(conv_id)
        if not conversation:
            conversation = self.create_conversation()
            conv_id = conversation.id
        
        conversation.messages.append(message)
        
        if len(conversation.messages) > self.max_history:
            conversation.messages = conversation.messages[-self.max_history:]
        
        self._save_conversation(conversation)
        
        return message
    
    def get_history(self, conv_id: str) -> list[Message]:
        conversation = self.get_conversation(conv_id)
        if not conversation:
            return []
        return conversation.messages
    
    def clear_history(self, conv_id: str) -> bool:
        result = self.redis.delete(f"conversation:{conv_id}")
        return result > 0
    
    def _save_conversation(self, conversation: Conversation):
        conv_dict = {
            "id": conversation.id,
            "created_at": conversation.created_at.isoformat(),
            "messages": [
                {"role": m.role, "content": m.content, "sources": None}
                for m in conversation.messages
            ]
        }
        self.redis.set(
            f"conversation:{conversation.id}",
            json.dumps(conv_dict),
            ex=60 * 60 * 24 * 30
        )
