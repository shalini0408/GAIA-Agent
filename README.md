---
title: GAIA Agent
sdk: static
app_file: index.html
---

# GAIA Agent

A multimodal AI agent built using LangGraph for the
Hugging Face Agents Course final assignment.

The agent selects and executes tools based on the question,
processes the results, and generates a final answer.

## Features

- Web search using Tavily and DuckDuckGo
- Academic paper search
- YouTube video and transcript analysis
- Audio transcription using Whisper
- Image analysis using Gemini
- Excel data processing
- Python execution using Docker
- Arithmetic calculations
- Automated evaluation and answer caching

## Technologies

Python, LangGraph, Groq, GPT-OSS, Gemini, Tavily,
Whisper, SQLite, Openpyxl and Docker.

## Setup

Install the dependencies:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Create a `.env` file and configure your API keys:

    GROQ_API_KEY=your_key
    GEMINI_API_KEY=your_key
    GEMINI_MODEL=your_model
    TAVILY_API_KEY=your_key

For Python execution, install and start Docker Desktop:

    docker pull python:3.12-slim

## Usage

Run the agent interactively:

    python agent.py

Evaluate all 20 questions:

    python evaluate.py

Evaluate specific questions:

    python evaluate.py --indices 1 5 10

Generated answers are automatically saved in `answers.json`.

## Evaluation and Submission

Submit generated answers to the official Hugging Face
Agents Course leaderboard:

    python submit.py --username YOUR_USERNAME --space YOUR_SPACE_CODE_URL --confirm

## Limitations

Answer accuracy depends on model capabilities, tool
availability, API limits and retrieved information.

No benchmark answers are hardcoded.

This static Space hosts the project source and overview.
The Python agent runs locally.

## Reference

[Hugging Face Agents Course](https://huggingface.co/learn/agents-course/unit4/hands-on)

## Certification

**Hugging Face Agents Course — Certificate of Excellence**

Final project covering AI agents, tool calling, LangGraph
workflows, multimodal processing and GAIA benchmark evaluation.

[View Certificate](https://drive.google.com/file/d/1m9NKYnz6UrKDOxVgsHUmqZZONA4B2Nux/view?usp=sharing)
