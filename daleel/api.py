import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from daleel.agent import app as agent

MAX_PER_MINUTE = 10
MAX_PER_DAY = 200

api = FastAPI(title="Daleel")
question_times = []


class Question(BaseModel):
    chat_id: str
    text: str = Field(min_length=1, max_length=500)


def check_limit():
    now = time.time()
    question_times[:] = [t for t in question_times if now - t < 86400]
    last_minute = [t for t in question_times if now - t < 60]
    if len(last_minute) >= MAX_PER_MINUTE or len(question_times) >= MAX_PER_DAY:
        raise HTTPException(status_code=429, detail="Too many questions. Try again later.")
    question_times.append(now)


@api.post("/ask")
def ask(question: Question):
    check_limit()
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question.text}], "steps": 0},
        {"configurable": {"thread_id": question.chat_id}},
    )
    return {"answer": result["messages"][-1]["content"]}