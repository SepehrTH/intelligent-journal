import json
import os
from typing import List, Dict, Optional, Text
from datetime import datetime
from app.models import Entry, Conversation
import uuid
from app.utils.embeddings import generate_embedding

from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

DATABASE_URL = "sqlite+aiosqlite:///data/journal.db"

Base = declarative_base()

class EntryDB(Base):
    __tablename__ = "entries"
    id = Column(String, primary_key=True)
    user_id = Column(String, default="default_user")
    timestamp = Column(DateTime)
    type = Column(String)
    content_text = Column(Text)
    tags = Column(Text)
    mood = Column(String, nullable=True)
    location = Column(String, nullable=True)
    embedding = Column(Text)    # This is a JSON string

class ConversationDB(Base):
    __tablename__ = "conversations"
    id = Column(String, primary_key=True)
    user_id = Column(String, default="default_user")
    created_at = Column(DateTime)
    messages = relationship("MessageDB", back_populates="conversation")


class MessageDB(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(String, ForeignKey("conversations.id"))
    role = Column(String)
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.now)
    conversation = relationship("ConversationDB", back_populates="messages")

engine = create_async_engine(DATABASE_URL)
AsyncSessionMaker = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)



async def load_entries() -> List[Dict]:
    async with AsyncSessionMaker() as session:
        result = await session.execute(select(EntryDB))
        db_entries = result.scalars().all()
        
        entries = []
        for db_entry in db_entries:
            entries.append({
                "id": db_entry.id,
                "timestamp": db_entry.timestamp,
                "type": db_entry.type,
                "content": {
                    "text": db_entry.content_text
                },
                "tags": json.loads(db_entry.tags),
                "mood": db_entry.mood,
                "location": db_entry.location,
                "embedding": json.loads(db_entry.embedding)
            })
        return entries

    

async def create_entry(entry: Entry) -> Entry:
    entry.id = str(uuid.uuid4())
    entry.timestamp = datetime.now()
    entry.embedding = generate_embedding(entry.content.get("text", ""))

    db_entry = EntryDB(
        id=entry.id,
        user_id="default_user",
        timestamp=entry.timestamp,
        type=entry.type,
        content_text=entry.content.get("text", ""),
        tags=json.dumps(entry.tags),
        mood=entry.mood,
        location=entry.location,
        embedding=entry.embedding
    )

    async with AsyncSessionMaker() as session:
        session.add(db_entry) # Return Pydantic model
        await session.commit()
    
    return entry


def _ensure_conversation_file():
    """Make sure the conversation directory and file exist"""
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(CONVERSATION_FILE):
        with open(CONVERSATION_FILE, 'w') as f:
            json.dump([], f)

async def create_conversation() -> Conversation:
    conversation = ConversationDB(
        id=str(uuid.uuid4()),
        user_id="default_user",
        created_at=datetime.now()
    )

    async with AsyncSessionMaker() as session:
        session.add(conversation)
        await session.commit()
    return Conversation(
        id=conversation.id,
        created_at=conversation.created_at,
        messages=[]
    )


# def load_conversations() -> List[Conversation]:
#     """Load a conversation from the data file"""
#     _ensure_conversation_file()
#     with open(CONVERSATION_FILE, 'r') as f:
#         conversations = json.load(f)
#     return [Conversation(**conversation) for conversation in conversations]


async def get_conversation_by_id(id: str) -> Optional[Conversation]:
    async with AsyncSessionMaker() as session:
        result = await session.execute(select(ConversationDB).where(ConversationDB.id == id))
        db_conversation = result.scalar_one_or_none()
        if db_conversation:
            return Conversation(
                id=db_conversation.id,
                created_at=db_conversation.created_at,
                messages=[Message(
                    role=message.role,
                    content=message.content
                ) for message in db_conversation.messages]
            )
        return None

async def update_conversation(id: str, instruction: str, new_message: Optional[Message] = None):
    # instruction can be either of "add", "delete"
    async with AsyncSessionMaker() as session:
        result = await session.execute(select(ConversationDB).where(ConversationDB.id == id))
        db_conversation = result.scalar_one_or_none()
        if not db_conversation:
            return None
        
        if instruction == "add" and new_message:
            # Create new MessageDB and add to conversation
            db_message = MessageDB(
                conversation_id=db_conversation.id,
                role=new_message.role,
                content=new_message.content,
                timestamp=datetime.now()
            )
            session.add(db_message)
            
        elif instruction == "delete":
            # Delete last message
            if db_conversation.messages:
                last_message = db_conversation.messages[-1]
                session.delete(last_message)

        else:
            return None

        await session.commit()
        await session.refresh(db_conversation)
        
        return Conversation(
            id=db_conversation.id,
            created_at=db_conversation.created_at,
            messages=[Message(role=m.role, content=m.content) for m in db_conversation.messages]
        )