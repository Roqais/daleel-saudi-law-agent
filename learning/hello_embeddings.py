import math
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


def embed(text):
    response = client.embeddings.create(model="gemini-embedding-001", input=text)
    return response.data[0].embedding


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


fired = embed("I got fired from my job")
print("Numbers per text:", len(fired))

for text in ["The employer terminates the contract", "Annual leave is 21 days", "أنهى صاحب العمل العقد"]:
    print(round(similarity(fired, embed(text)), 3), text)