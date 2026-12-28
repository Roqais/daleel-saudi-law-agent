import json

with open("data/articles.json", encoding="utf-8") as f:
    articles = json.load(f)

def search_law(query):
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
    return results[:5]

if __name__ == "__main__":
    for score, article in search_law("Article 80"):
        print(score, article["number"], article["text"][:80])