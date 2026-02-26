import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from app.db import get_db
from app.llm import get_llm
from app.nl2sql_chain import build_chain

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str
    mode: str

db = get_db()
llm = get_llm()
chain = build_chain(llm, db)

@app.post("/ask")
async def ask_question(req: QueryRequest):
    try:
        response = chain({"question": req.question, "mode": req.mode})
        return response
    
    except Exception as e:
        print(f"SERVER ERROR: {str(e)}")
        return {
            "answer": "System Error: Unable to process the request.",
            "data": [],
            "type": "chat"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)