# Groq Weather & News Agent

An AI agent built with the OpenAI Agents SDK and Groq API.

## Features

- Groq LLM integration
- OpenAI Agents SDK
- Weather tool
- News tool
- Automatic tool selection
- Async execution
- Interactive CLI

## Architecture

User
  ↓
OpenAI Agents SDK
  ↓
Groq API
  ↓
Weather & News Agent
  ↓
┌─────────────────────┐
│ Weather Tool        │ → Open-Meteo
│ News Tool           │ → Google News RSS
└─────────────────────┘

## Installation

```bash
python -m venv .venv