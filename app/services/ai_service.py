from groq import Groq
from app.services.rag_service import search_entries
from app.models import Conversation, Message
from app.database import get_conversation_by_id, create_conversation, save_conversation
from dotenv import load_dotenv
import os
from typing import Optional
import uuid

load_dotenv()

groq_client = Groq()

SYSTEM_PROMPT_PATH = "./app/prompts/system_prompt.txt"
with open(SYSTEM_PROMPT_PATH, "r") as f:
    SYSTEM_PROMPT = f.read()

def chat_with_journal(query: str, id: Optional[str] = None) -> str:
    conversation = get_conversation_by_id(id)
    if not conversation:
        conversation = create_conversation()

    entries = search_entries(query)
    if not entries:
        return "I couldn't find any relevant journal entries to answer that question."
    entries_text = "\n\n".join([
        f"On {entry['timestamp']}, they wrote: {entry['content']['text']}" + 
        (f" (Mood: {entry.get('mood')})" if entry.get('mood') else "")
        for entry in entries
    ])

    conversation.messages.append(Message(role="user", content=query))


    messages_for_groq = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in conversation.messages:
        messages_for_groq.append(msg.model_dump())

    messages_for_groq.append({
    "role": "system",
    "content": f"Context from past conversations:\n\n{entries_text}"
    })

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages_for_groq
    )
    conversation.messages.append(Message(role="assistant", content=response.choices[0].message.content))
    save_conversation(conversation)
    return {
        "response": response.choices[0].message.content, 
        "conversation_id": conversation.id
    }