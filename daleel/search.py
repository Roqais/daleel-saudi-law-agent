import json
import os

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    timeout=60,
    max_retries=2,
)

with open("data/articles.json", encoding="utf-8") as f:
    articles = json.load(f)

vectors = np.load("data/embeddings.npy")


def keyword_search(query):
    words = query.lower().split()
    results = []
    for article in articles:
        text = article["text"].lower()
        score = 0
        for word in words:
            if word in text:
                score += 1
        if "article" in words and article["number"] in words:
            score += 10
        if score > 0:
            results.append((score, article))
    results.sort(key=lambda r: r[0], reverse=True)
    return results[:10]


def semantic_search(query):
    response = client.embeddings.create(model="gemini-embedding-001", input=query)
    query_vector = np.array(response.data[0].embedding)
    scores = vectors @ query_vector
    best = np.argsort(scores)[::-1][:10]
    return [(float(scores[i]), articles[i]) for i in best]


def search_law(query):
    keyword = keyword_search(query)
    if keyword and keyword[0][0] >= 10:
        return keyword[:5]

    points = {}
    for results in [keyword, semantic_search(query)]:
        for rank, (score, article) in enumerate(results, start=1):
            number = article["number"]
            points[number] = points.get(number, 0) + 1 / (60 + rank)

    by_number = {article["number"]: article for article in articles}
    best = sorted(points, key=points.get, reverse=True)[:5]
    return [(points[number], by_number[number]) for number in best]


if __name__ == "__main__":
    for query in ["final settlement payment deadline", "Article 80"]:
        print(query, "->", [a["number"] for s, a in search_law(query)])