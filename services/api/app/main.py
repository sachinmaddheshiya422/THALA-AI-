import os, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB = Path(os.getenv("THALA_DB", "thala.sqlite3"))
app = FastAPI(title="THALA API", version="0.1.0", description="Phase 1 conversational API")
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

@app.on_event("startup")
def init_db():
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS conversations(id TEXT PRIMARY KEY,title TEXT,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY,conversation_id TEXT NOT NULL,role TEXT NOT NULL,content TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE);''')

class NewConversation(BaseModel): title: str = Field(default="New conversation", max_length=120)
class Turn(BaseModel): content: str = Field(min_length=1, max_length=20000)

def now(): return datetime.now(timezone.utc).isoformat()

@app.get("/health")
def health(): return {"status":"ok","service":"thala-api","mode":"phase-1"}

@app.post("/v1/conversations")
def create_conversation(body: NewConversation):
    ident=str(uuid.uuid4()); stamp=now()
    with connect() as c: c.execute("INSERT INTO conversations VALUES(?,?,?)",(ident,body.title,stamp))
    return {"id":ident,"title":body.title,"created_at":stamp}

@app.get("/v1/conversations")
def list_conversations():
    with connect() as c: rows=c.execute("SELECT * FROM conversations ORDER BY created_at DESC LIMIT 100").fetchall()
    return [dict(r) for r in rows]

@app.get("/v1/conversations/{conversation_id}/messages")
def get_messages(conversation_id:str):
    with connect() as c:
        if not c.execute("SELECT 1 FROM conversations WHERE id=?",(conversation_id,)).fetchone(): raise HTTPException(404,"Conversation not found")
        rows=c.execute("SELECT id,role,content,created_at FROM messages WHERE conversation_id=? ORDER BY created_at",(conversation_id,)).fetchall()
    return [dict(r) for r in rows]

async def generate(history):
    key=os.getenv("OPENAI_API_KEY")
    if not key:
        return "THALA is running in local demo mode. Add an OpenAI-compatible API key to the API environment to enable model responses. Your conversation is saved locally; external actions and persistent personal memory are not enabled yet."
    base=os.getenv("OPENAI_BASE_URL","https://api.openai.com/v1").rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=45) as client:
            r=await client.post(base+"/chat/completions",headers={"Authorization":f"Bearer {key}"},json={"model":os.getenv("OPENAI_MODEL","gpt-4o-mini"),"messages":[{"role":"system","content":"You are THALA, a helpful AI companion. Be clear, warm, honest about uncertainty, and never claim to have human feelings or consciousness."}]+history})
            r.raise_for_status(); return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        raise HTTPException(502,"Model provider request failed; check provider configuration and try again.") from e

@app.post("/v1/conversations/{conversation_id}/messages")
async def send_message(conversation_id:str, body:Turn):
    with connect() as c:
        if not c.execute("SELECT 1 FROM conversations WHERE id=?",(conversation_id,)).fetchone(): raise HTTPException(404,"Conversation not found")
        old=c.execute("SELECT role,content FROM messages WHERE conversation_id=? ORDER BY created_at DESC LIMIT 20",(conversation_id,)).fetchall()
        history=[{"role":r["role"],"content":r["content"]} for r in reversed(old)]+[{"role":"user","content":body.content}]
        uid=str(uuid.uuid4()); stamp=now()
        c.execute("INSERT INTO messages VALUES(?,?,?,?,?)",(uid,conversation_id,"user",body.content,stamp))
    answer=await generate(history)
    aid=str(uuid.uuid4()); stamp=now()
    with connect() as c: c.execute("INSERT INTO messages VALUES(?,?,?,?,?)",(aid,conversation_id,"assistant",answer,stamp))
    return {"user_message":{"id":uid,"role":"user","content":body.content},"assistant_message":{"id":aid,"role":"assistant","content":answer,"created_at":stamp},"provider":"openai-compatible" if os.getenv("OPENAI_API_KEY") else "local-demo"}
