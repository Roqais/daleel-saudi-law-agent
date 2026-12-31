from fastapi import FastAPI
from pydantic import BaseModel, Field

from daleel.agent import app as agent

api = FastAPI(title="Daleel")

class Question(BaseModel):
    chat_id: str
    text: str = Field(min_length=1, max_length=500)

@api.post("/ask")
def ask(question: Question):
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question.text}], "steps": 0},
        {"configurable": {"thread_id": question.chat_id}},
    )
    return {"answer": result["messages"][-1]["content"]}