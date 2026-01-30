from fastapi import FastAPI, APIRouter
from app.models import Entry, ChatRequest
from app.database import create_entry, load_entries, init_db
from app.services.ai_service import chat_with_journal


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize the database
    await init_db()
    yield


app = FastAPI(lifespan=lifespan)

api_v1 = APIRouter(prefix="/api/v1")

@api_v1.post("/entries")
def create_entry_endpoint(entry: Entry):
    return create_entry(entry).model_dump(mode="json")

@api_v1.get("/entries")
def get_entries_endpoint():
    return load_entries()

@api_v1.post("/chat")
def chat_endpoint(chat_request: ChatRequest):
    return chat_with_journal(chat_request.query, chat_request.conversation_id)

app.include_router(api_v1)