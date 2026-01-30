from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict
import uuid

class Entry(BaseModel):
    id: Optional[str] = None  # Set in create_entry function
    user_id: str = "default_user"
    timestamp: Optional[datetime] = None  # Set in create_entry function
    type: str = "text"
    content: Dict = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    mood: Optional[str] = None
    location: Optional[str] = None
    embedding: List[float] = Field(default_factory=list)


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