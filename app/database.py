import json
import os
from typing import List, Dict, Optional
from datetime import datetime
from app.models import Entry, Conversation
import uuid
from app.utils.embeddings import generate_embedding


DATA_FILE = "data/entries.json"
CONVERSATION_FILE = "data/conversations.json"

def _ensure_data_file():
    """Make sure the data directory and file exist"""
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w') as f:
            json.dump([], f)

def load_entries() -> List[Entry]:
    """Load entries from the data file"""
    _ensure_data_file()
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_entries(entries: List[Dict]):
    """Save all entries to JSON file"""
    _ensure_data_file()
    with open(DATA_FILE, 'w') as f:
        json.dump(entries, f, indent=2,default=str)

def create_entry(entry: Entry) -> Entry:
    entries = load_entries()
    entry.id = str(uuid.uuid4())
    entry.timestamp = datetime.now()
    entry.embedding = generate_embedding(entry.content["text"])
    entries.append(entry.model_dump())
    save_entries(entries)
    return entry


def _ensure_conversation_file():
    """Make sure the conversation directory and file exist"""
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(CONVERSATION_FILE):
        with open(CONVERSATION_FILE, 'w') as f:
            json.dump([], f)

def create_conversation() -> Conversation:
    """Create a new conversation"""
    _ensure_conversation_file()

    conversation = Conversation(
        id=str(uuid.uuid4()),
        created_at=datetime.now(),
        messages=[]
    )

    conversations = load_conversations()
    conversations.append(conversation)
    conversations = [c.model_dump() for c in conversations]
    with open(CONVERSATION_FILE, 'w') as f:
        json.dump(conversations, f, indent=2,default=str)
    return conversation

def load_conversations() -> List[Conversation]:
    """Load a conversation from the data file"""
    _ensure_conversation_file()
    with open(CONVERSATION_FILE, 'r') as f:
        conversations = json.load(f)
    return [Conversation(**conversation) for conversation in conversations]

def save_conversation(conversation: Conversation):
    """Save ALL conversations to the data file"""
    conversations = load_conversations()
    for i, c in enumerate(conversations):
        if c.id == conversation.id:
            conversations[i] = conversation
            break
    else:
        conversations.append(conversation)

    conversations = [c.model_dump() for c in conversations]
    with open(CONVERSATION_FILE, 'w') as f:
        json.dump(conversations, f, indent=2,default=str)
    return conversation


def get_conversation_by_id(id: str) -> Optional[Conversation]:
    """Get a conversation by id"""
    conversations = load_conversations()
    for conversation in conversations:
        if conversation.id == id:
            return conversation
    return None

# def update_conversation(conversation: Conversation, message: Message) -> Optional[Conversation]:
#     """Update a conversation"""

#     # Verify conversation exists
#     if not conversation:
#         return None

#     conversation.messages.append(message.model_dump())
#     save_conversation(conversation)
#     return conversation