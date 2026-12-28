import os
from dotenv import load_dotenv
from openai import OpenAI
from search import search_law
import json

load_dotenv()

MODEL = "gemini-3.1-flash-lite"

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    timeout=60,
    max_retries=0,
)

question = "Can I get fired from my job without notice?"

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

messages = [
    {"role": "system", "content": "Answer ONLY from articles found with search_law. Name the article. Search again with different words if needed. If you can't find it, say: I couldn't find that."},
    {"role": "user", "content": question},
]

for step in range(5):
    response = client.chat.completions.create(
        model=MODEL, messages=messages, tools=tools
    )
    message = response.choices[0].message

    if not message.tool_calls:
        print("\nANSWER:", message.content)
        break

    messages.append(message)
    for call in message.tool_calls:
        args = json.loads(call.function.arguments)
        results = search_law(args["query"])
        print("Searched:", args["query"], "->", [a["number"] for s, a in results])
        text = "\n\n".join(f"Article {a['number']}: {a['text']}" for s, a in results)
        messages.append({"role": "tool", "tool_call_id": call.id, "content": text or "No articles found."})
else:
    print("I couldn't find that.")