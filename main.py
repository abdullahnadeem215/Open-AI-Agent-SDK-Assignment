import asyncio
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import (
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)

from tools import get_weather, get_news


load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from the .env file")


# Groq is OpenAI-compatible, so the OpenAI Agents SDK
# can use Groq through OpenAIChatCompletionsModel.
client = AsyncOpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)

# Groq is not OpenAI, so disable OpenAI tracing.
set_tracing_disabled(True)

model = OpenAIChatCompletionsModel(
    model="openai/gpt-oss-20b",
    openai_client=client,
)


agent = Agent(
    name="Weather & News Assistant",
    model=model,
    instructions="""
You are a helpful Weather and News Assistant.

Your job is to provide useful, concise and accurate information.

You have two tools:

1. get_weather
   - Use this whenever the user asks about weather, temperature,
     rain, humidity, wind, forecast, or weather conditions.

2. get_news
   - Use this whenever the user asks for current news, latest news,
     headlines, breaking news, or news about a specific topic.

Rules:

- ALWAYS use the appropriate tool for weather or news questions.
- Never invent current weather information.
- Never invent current news.
- If a user asks for both weather and news, use BOTH tools.
- Clearly separate weather information from news information.
- If a tool fails, explain that the information could not be retrieved.
- For normal conversational questions that do not require either tool,
  answer directly.
""",
    tools=[
        get_weather,
        get_news,
    ],
)


async def main():
    print("=" * 60)
    print("Weather & News Agent")
    print("Powered by Groq + OpenAI Agents SDK")
    print("Type 'exit' to quit.")
    print("=" * 60)

    while True:
        user_input = input("\nYou: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not user_input:
            continue

        try:
            result = await Runner.run(
                agent,
                user_input,
            )

            print(f"\nAgent: {result.final_output}")

        except Exception as exc:
            print(f"\nError: {exc}")


if __name__ == "__main__":
    asyncio.run(main())