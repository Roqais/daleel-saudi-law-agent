import os
from dotenv import load_dotenv
from openai import OpenAI
from search import search_law

load_dotenv()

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

response = client.chat.completions.create(
    model="gemini-3.5-flash",
    messages=[{"role": "user", "content": question}],
    tools=tools,
)
print(response.choices[0].message.tool_calls)