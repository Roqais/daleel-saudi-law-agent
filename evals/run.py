"""Ask the agent every question in eval_questions.json and print a score."""
import json
import re
import time

from daleel.agent import app, get_article_numbers

PAUSE = 8  # seconds between questions, to stay under the free tier's limit

with open("evals/questions.json", encoding="utf-8") as f:
    questions = json.load(f)


def ask(number, question):
    config = {"configurable": {"thread_id": f"eval-{number}"}}
    result = app.invoke(
        {"messages": [{"role": "user", "content": question}], "steps": 0}, config
    )
    return result["messages"][-1]["content"]


def is_correct(item, answer):
    text = answer.lower()
    if item["article"] is None:
        return "couldn't find" in text
    right_article = item["article"] in get_article_numbers(answer)
    right_fact = any(re.search(rf"\b{re.escape(fact)}\b", text) for fact in item["must_say"])
    return right_article and right_fact


passed, errors, failures = 0, 0, []
for number, item in enumerate(questions, start=1):
    print(f"\n{number}. {item['question']}")
    try:
        answer = ask(number, item["question"])
    except Exception as error:
        errors += 1
        print("ERROR:", type(error).__name__)
    else:
        if is_correct(item, answer):
            passed += 1
            print("PASS")
        else:
            failures.append((item, answer))
            print("FAIL")
    time.sleep(PAUSE)

print(f"\n===== SCORE: {passed}/{len(questions)}  (errors: {errors}) =====")
for item, answer in failures:
    print(f"\nFAILED: {item['question']}\nExpected article: {item['article']}\nGot: {answer}")
