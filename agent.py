import os
from dotenv import load_dotenv
from openai import OpenAI
from search import search_law

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

question = "How long can probation be in Saudi Arabia?"

context = ""
for score, article in search_law("probation period"):
    context += f"Article {article['number']}: {article['text']}\n\n"

prompt = f"""Answer using ONLY these articles. Name the article you used.
If the answer is not there, say "I couldn't find that".

{context}
Question: {question}"""

response = client.chat.completions.create(
    model="gemini-3.5-flash",
    messages=[{"role": "user", "content": prompt}],
)
print(response.choices[0].message.content)