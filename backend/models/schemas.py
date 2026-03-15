from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BookBase(BaseModel):
    title: str
    author: str


class BookCreate(BookBase):
    pass


class Book(BookBase):
    id: str
    added_at: datetime
    chunk_count: int
    tags: list[str] = []

    class Config:
        from_attributes = True


class Passage(BaseModel):
    id: str
    book_id: str
    chapter: str
    text: str
    chunk_index: int

    class Config:
        from_attributes = True


class SourceCitation(BaseModel):
    book_title: str
    author: str
    chapter: str
    passage: str
    relevance_score: float


class MessageCreate(BaseModel):
    role: str
    content: str


class Message(BaseModel):
    role: str
    content: str
    sources: Optional[list[SourceCitation]] = None

    class Config:
        from_attributes = True


class ConversationCreate(BaseModel):
    pass


class Conversation(BaseModel):
    id: str
    messages: list[Message] = []
    created_at: datetime

    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    question: str
    conversation_id: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]
    conversation_id: str


class UploadResponse(BaseModel):
    book: Book
    passages_processed: int
