from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    question: str
    tries: int
    articles: list
    answer: str


def search(state):
    tries = state["tries"] + 1
    print("search, try", tries)
    if tries < 3:
        return {"tries": tries, "articles": []}
    return {"tries": tries, "articles": ["80"]}


def answer(state):
    print("answer")
    return {"answer": f"I found articles {state['articles']}"}


def next_step(state):
    if state["articles"]:
        return "answer"
    return "search"


graph = StateGraph(State)
graph.add_node("search", search)
graph.add_node("answer", answer)

graph.add_edge(START, "search")
graph.add_conditional_edges("search", next_step)
graph.add_edge("answer", END)

app = graph.compile()
print(app.invoke({"question": "Can I be fired?", "tries": 0}))