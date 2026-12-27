import os

from dotenv import load_dotenv
from openai import OpenAI

from .prompts import system_prompt

load_dotenv()


def generate_reply(history):
    """history is a list of {"role": ..., "content": ...} dicts."""
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ["OPENROUTER_API_KEY"],
    )
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "system", "content": system_prompt()}, *history],
    )
    return response.choices[0].message.content