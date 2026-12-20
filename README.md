---
title: GAIA Agent
sdk: static
app_file: index.html
---
# GAIA-Agent — multimodal LangGraph assistant

An original modular implementation for the Hugging Face Agents Course final assignment. It contains **no GAIA answers, cached ground truth or benchmark-specific question rules**.

## Quick start (macOS)

Open Terminal in the project folder. For a new installation with Python 3.11 or 3.12, run the following commands.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
touch .env
```

Set `GROQ_API_KEY` in `.env` for text and Whisper transcription. Text requests send questions and relevant evidence to Groq. The agent tries GPT-OSS 120B, then GPT-OSS 20B once on temporary errors or malformed responses. Without this key, text uses Gemini. Set `GEMINI_API_KEY` for Gemini text or media. Select an available model with `GEMINI_MODEL`. Set `TAVILY_API_KEY` for search and page extraction. DuckDuckGo provides fallback search. Keep keys private. API usage may incur charges.

Optional for question files requiring actual Python execution: install and start Docker Desktop, then run:

```bash
docker pull python:3.12-slim
```

The supplied Python file runs in a disposable restricted container with no network or API credentials. We do NOT run downloaded code on the host. If Docker is absent, that question fails explicitly and the evaluator continues. Do not use local exec as a substitute.

## Run

```bash

# Single interactive text question:
python agent.py

# First ten official questions, retaining previous successful responses:
python evaluate.py --limit 10

# Rerun the first ten, overwrite only on successful generation:
python evaluate.py --limit 10 --force

# All 20:
python evaluate.py

# One particular question (one-based index):
python evaluate.py --indices 10 12 14 19

# Check a single text question using a public reference page (replace URL and index)
python evaluate.py --indices 1 --source https://example.org/table --force

# Print question indices:
python evaluate.py --list
```

You may copy your existing valid answers.json into this project if you want to resume; otherwise a new file is created after the first successful answer. Do not mix in manually supplied or other agents' answers. A successful saved answer is not proof of correctness.

Each question gets a separate subprocess and a 150-second timeout by default. The evaluator waits 8 seconds between attempts. Adjust with `--timeout 180 --delay 30` if needed. Invalid existing JSON is reported without overwriting it; a missing or empty file starts a new list.

## Architecture
- `config.py` / `llm.py`: model and credentials.
- `agent.py` uses LangGraph to route attachments, single videos, numeric expressions and short factual questions. Short factual questions can go directly to a search provider as written. For other questions Gemini can answer directly or request tools. Follow-up planning uses keyword rules and tool failures, so it can miss multi-step questions. The default limits are two research rounds and four tool calls.
- `tools/web_search.py`: Tavily / DuckDuckGo search and Tavily extraction.
- `tools/paper_search.py`: Crossref/arXiv literature metadata and abstracts; webpage tool can follow public links. Not a guaranteed full-text retrieval service.
- `tools/media.py` handles image and video analysis with Gemini and audio transcription with Groq Whisper or Gemini.
- `tools/youtube.py` searches transcripts for quoted dialogue and uses Gemini for video analysis.
- `tools/excel.py`: openpyxl/CSV import, read-only SQLite calculation selected via structured model response; not spreadsheet editing.
- `tools/python_executor.py`: actual Python code execution in Docker, without LLM-generated execution.
- `tools/arithmetic.py`: safe bounded numeric AST evaluation.
- `evaluate.py`: official questions API, local resumable answers, timeouts.
- `submit.py`: opt-in official submission.

## Scoring
Create a public Hugging Face Space with the actual agent source (never the .env). Use its real code URL. Submission updates the course leaderboard, so it is never automatic:

```bash
python submit.py --username YOUR_USERNAME --space https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE/tree/main
# After verifying the Space and generated answers, add --confirm.
```

## Limitations
The external APIs, YouTube public video availability, model access, rate limits, network restrictions, article access, transcription and visual interpretation can still fail. Chess images use general vision analysis, not a chess engine. Excel assumes the first nonempty row is the header, SQL is read-only, and large/irregular workbooks may need a dedicated parser. The attachment cap is 20 MB. PDFs support extractable text, not OCR. Docker execution supports standard-library programs; third-party dependencies are not installed. The timeout can interrupt a long question. A generated answer can be wrong. No minimum benchmark score is promised.

Sources and APIs:
- https://huggingface.co/learn/agents-course/unit4/hands-on
- https://docs.langchain.com/oss/python/langgraph/graph-api
- https://ai.google.dev/gemini-api/docs/models
- https://ai.google.dev/gemini-api/docs/structured-output
- https://ai.google.dev/gemini-api/docs/video-understanding
- https://ai.google.dev/gemini-api/docs/audio
- https://docs.tavily.com/documentation/api-reference/endpoint/search
- https://docs.tavily.com/documentation/api-reference/endpoint/extract
