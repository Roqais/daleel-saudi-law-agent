import json
import os

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

with open("data/articles.json", encoding="utf-8") as f:
    articles = json.load(f)

texts = [article["text"] for article in articles]
response = client.embeddings.create(model="gemini-embedding-001", input=texts)
vectors = np.array([item.embedding for item in response.data], dtype="float32")

np.save("data/embeddings.npy", vectors)
print("Saved:", vectors.shape)