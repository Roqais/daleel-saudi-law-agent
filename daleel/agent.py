import json
import operator
import os
from typing import Annotated, TypedDict
import re

from dotenv import load_dotenv
from langgraph.graph import START, END, StateGraph
from openai import BadRequestError, OpenAI
from daleel.search import search_law
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

MODEL = "gemini-3.1-flash-lite"
MAX_STEPS = 5

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    timeout=60,
    max_retries=2,
)

SYSTEM = "Answer ONLY from articles found with search_law. Name the article. Search again with different words if needed. If you can't find it, say: I couldn't find that."


tools = [{
    "type": "function",
    "function": {
        "name": "search_law",
        "description": "Search Saudi labour law articles. The articles are in ENGLISH, so always search with 2-4 English keywords. Use formal legal words, e.g. 'terminate' instead of 'fired'.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
}]

class State(TypedDict):
    messages: Annotated[list, operator.add]
    steps: int

def ask_ai(state):
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": SYSTEM}] + state["messages"],
            tools=tools,
        )
    except BadRequestError as error:
        print("GOOGLE SAYS:", error.response.text)
        raise
    message = response.choices[0].message.model_dump(exclude_none=True)
    return {"messages": [message], "steps": state["steps"] + 1}

def run_search(state):
    new_messages = []
    for call in state["messages"][-1]["tool_calls"]:
        query = json.loads(call["function"]["arguments"])["query"]
        results = search_law(query)
        print("Searched:", query, "->", [a["number"] for s, a in results])
        text = "\n\n".join(f"Article {a['number']}: {a['text']}" for s, a in results)
        new_messages.append({
            "role": "tool",
            "tool_call_id": call["id"],
            "content": text or "No articles found.",
        })
    return {"messages": new_messages}

def not_found(state):
    questions = [m["content"] for m in state["messages"] if m["role"] == "user"]
    if re.search(r"[\u0600-\u06FF]", questions[-1]):
        text = "لم أجد ذلك في مواد النظام المتاحة لدي."
    else:
        text = "I couldn't find that."
    return {"messages": [{"role": "assistant", "content": text}]}


def give_up(state):
    return not_found(state)

def get_article_numbers(text):
    text = text.lower().replace("*", "")
    numbers = re.findall(r"(?:article|مادة) (?:(?:و?ال\S+|بعد) )*\(?(\d+)", text)
    for group in re.findall(r"articles ([\d ,and]+)", text):
        numbers += re.findall(r"\d+", group)
    return {str(int(number)) for number in numbers}


def check_sources(state):
    found = set()
    for message in state["messages"]:
        if message["role"] == "tool":
            found.update(re.findall(r"^Article (\d+)", message["content"], re.M))

    claimed = get_article_numbers(state["messages"][-1]["content"])
    print("Claimed:", claimed, "Fake:", claimed - found)

    if claimed and claimed <= found:
        return {}
    print("BLOCKED:", state["messages"][-1]["content"])
    return not_found(state)


def next_step(state):
    if not state["messages"][-1].get("tool_calls"):
        return "check_sources"
    if state["steps"] >= MAX_STEPS:
        return "give_up"
    return "run_search"


graph = StateGraph(State)
graph.add_node("ask_ai", ask_ai)
graph.add_node("run_search", run_search)
graph.add_node("give_up", give_up)
graph.add_node("check_sources", check_sources)

graph.add_edge(START, "ask_ai")
graph.add_conditional_edges("ask_ai", next_step)
graph.add_edge("run_search", "ask_ai")
graph.add_edge("check_sources", END)
graph.add_edge("give_up", END)

app = graph.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "chat-1"}}
    while True:
        question = input("\nAsk (or type exit): ")
        if question == "exit":
            break
        result = app.invoke(
            {"messages": [{"role": "user", "content": question}], "steps": 0},
            config,
        )
        print("\nANSWER:", result["messages"][-1]["content"])   