# Build notes

Problems I found while building Daleel, and how I fixed them.

## 1. The source page had a typo
Article 101 is labelled "Article 10" on the ministry's English page.
**Fix:** relabelled it as 101 and kept a note of the original.

## 2. Keyword search was right by luck
"fired from job" returned Article 80, but it only matched "from" and "job".
**Lesson:** check why a result came back, not only whether it looks right.

## 3. The model gave an outdated answer
**Question:** How long can probation be in Saudi Arabia?
- **From memory:** 90 days, extendable to 180 with a written agreement. Outdated.
- **With the articles (RAG):** 180 days in total, citing Article 53. Correct.

## 4. The model searched in the wrong language
Asked in English about being fired without notice, it searched in Arabic.
The articles are in English, so nothing would have matched.
**Fix:** the tool description now says to use English legal keywords.
**Result:** it searched for "without notice termination".

## 5. Top 3 was not enough
For "annual leave duration", Article 109 ranked 4th.
**Fix:** return the top 5 results, so the agent sees it.

## 6. First evaluation: 19/20
The miss: the agent searched "final settlement payment deadline",
but Article 88 says "settle all their entitlements".
**Next:** add semantic search and run the same 20 questions again.

## 7. Hybrid search: 20/20
Added embeddings and combined them with keyword search (RRF).
- Right article ranked first: 9/15 -> 13/15 on the same searches.
- 19 -> 20 is not proof alone: the model chose different search words
  for the question that had failed.
**Next:** harder questions, and questions in Arabic.

## 8. Vague questions
"And before that?" in a new chat: it asked for clarification,
but still added a guess with real articles, which passes the source check.
**Idea:** when the question is unclear, only ask, don't guess.