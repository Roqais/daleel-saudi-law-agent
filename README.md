# Daleel (دليل)

**[Try the live demo](https://daleel-saudi-law-agent.vercel.app)** (the first answer can take about a minute while the free server wakes up)

An AI agent for Saudi labour law. Ask a question in plain English and it searches the official text, answers from what it finds, and tells you which article it used. If the answer isn't there, it says so.

I built it after a chatbot gave me an outdated labour rule with a real article number next to it. It looked right, and I only caught it because I had the current law open. Daleel only answers from the text it has, and checks its own sources before replying.

## How it works

```mermaid
flowchart LR
    Q[Question] --> A[Agent]
    A <--> S[Search the law]
    A --> C[Check sources]
    C --> R[Answer]
```

The agent is a LangGraph loop around Gemini. The model writes its own search query, reads the results, and either searches again or answers. It gets five steps, then the code stops it.

Search is a mix of keyword matching and embeddings, merged with Reciprocal Rank Fusion. People say "fired" and the law says "terminate", so keywords alone weren't enough.

Before an answer goes out, plain code checks that every article it cites actually came back from the search. If one didn't, the answer is dropped.

## Setup

Python 3.11+ and a free [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/Roqais/daleel-saudi-law-agent.git
cd daleel-saudi-law-agent
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Put your key in a `.env` file:

```
GEMINI_API_KEY=your_key_here
```

```bash
python -m daleel.agent   # ask questions
python -m pytest         # tests
python -m evals.run      # evaluation
```

## Use it from Claude

The search is also an MCP server, so other AI apps can use it. With the virtual environment active, open Claude Code in this folder and approve the `daleel` server. The app writes the answer itself, so the source check doesn't apply there.

## Evaluation

There are 20 test questions. 15 have an answer in the text and 5 don't, and for those it has to refuse.

|  | Keyword only | Hybrid |
|---|---|---|
| Passed | 19/20 | 20/20 |
| Correct article ranked first | 9/15 | 13/15 |

It's a small set and one run each, so take the first row lightly. The second row compares both searches on the same queries.

## Limits

- Covers contracts, wages, working hours and leave (Articles 50 to 118), not the full law.
- The source check catches invented articles, not a real article that has been misread.
- You can ask in Arabic or English, but the articles are in English and the evaluation      doesn't cover Arabic yet.
- Questions go to Google's API, so leave out personal details.

[docs/notes.md](docs/notes.md) has the problems I ran into along the way.

The law text is from the Ministry of Human Resources and Social Development ([contracts](https://www.hrsd.gov.sa/en/node/5576001), [wages, hours and leave](https://www.hrsd.gov.sa/en/node/5576008)), downloaded December 2026. This isn't legal advice.

Built by Roqais Mahmood.