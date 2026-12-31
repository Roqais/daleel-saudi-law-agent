from daleel.agent import check_sources


def run_check(answer):
    state = {
        "messages": [
            {"role": "user", "content": "How much annual leave do I get?"},
            {"role": "tool", "content": "Article 109: twenty-one days of annual leave..."},
            {"role": "assistant", "content": answer},
        ],
        "steps": 2,
    }
    return check_sources(state)


def test_real_article_passes():
    assert run_check("Article 109 gives you 21 days.") == {}


def test_fake_article_is_blocked():
    result = run_check("Article 200 gives you 40 days.")
    assert result["messages"][0]["content"] == "I couldn't find that."


def test_answer_without_article_is_blocked():
    result = run_check("You get 40 days.")
    assert result["messages"][0]["content"] == "I couldn't find that."

def test_wrong_fact_passes():
    assert run_check("Article 109 gives you 40 days.") == {}

def test_arabic_article_passes():
    assert run_check("مادة 109 gives you 21 days.") == {}

def test_arabic_digits_pass():
    assert run_check("المادة ١٠٩ تمنحك ٢١ يومًا.") == {}

def test_arabic_words_and_digits_pass():
    assert run_check("وفقاً للمادة التاسعة بعد المائة (109)، لك 21 يوماً.") == {}