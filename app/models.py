from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict

class Entry(BaseModel):
    id: Optional[str] = None
    # user_id: int
    timestamp: datetime
    type: str = "text"  # "text", "voice", "image", or "mixed"
    content: Dict
    tags: List[str] = Field(default_factory=list)
    mood: Optional[str] = None
    location: Optional[str] = None
    embedding: Optional[List[float]] = None
    # related_calendar_events: List[str] = Field(default_factory=list)
    # related_entries: List[str] = Field(default_factory=list)


class Conversation(BaseModel):
    id: str
    created_at: datetime
    messages: List[Message]

class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None