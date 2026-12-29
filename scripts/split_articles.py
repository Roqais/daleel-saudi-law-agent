"""Split the saved HRSD labour law pages into articles -> data/articles.json"""
import html
import json
import re
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
SOURCES = {
    "contracts.html": "https://www.hrsd.gov.sa/en/node/5576001",
    "hours_leave.html": "https://www.hrsd.gov.sa/en/node/5576008",
}
# A line that is only "Article 53:", "Article 60 :" or "Article 79:(Bis)"
HEADING = re.compile(r"Article (\d+)\s*:\s*(\(Bis\))?")


def split_page(page, url):
    # The law text sits in one <div>; everything outside it is menus and footer.
    body = re.search(r'field--name-seeds-body[^>]*><div>(.*?)</div>', page, re.S).group(1)
    articles, lines = [], None
    for raw in body.splitlines():
        text = html.unescape(re.sub(r"<[^>]+>", "", raw)).strip()
        heading = HEADING.fullmatch(text)
        if heading:
            lines = []
            number = " ".join(filter(None, heading.groups()))
            articles.append({"number": number, "text": lines, "source_url": url})
        elif "text-align-center" in raw:
            lines = None  # section title: belongs to no article
        elif text:
            if lines is None:
                raise ValueError(f"Text outside any article: {text!r}")
            lines.append(text)
    for article in articles:
        article["text"] = "\n".join(article["text"])
    return articles


articles = []
for name, url in SOURCES.items():
    articles += split_page((DATA / name).read_text(encoding="utf-8"), url)

# The ministry's page labels Article 101 as "Article 10"
for article in articles:
    if article["number"] == "10":
        article["number"] = "101"
        article["note"] = "Labelled 'Article 10' on the source page"

(DATA / "articles.json").write_text(
    json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8"
)

numbers = [int(a["number"].split()[0]) for a in articles]
expected = range(numbers[0], numbers[-1] + 1)
print("Articles:", len(articles))
print("Missing:", [n for n in expected if n not in numbers])
print("Unexpected:", [n for n in numbers if n not in expected])
for article in articles:
    if article["number"] in ("53", "54", "109"):
        print(f"\nArticle {article['number']} ({article['source_url']})\n{article['text']}")