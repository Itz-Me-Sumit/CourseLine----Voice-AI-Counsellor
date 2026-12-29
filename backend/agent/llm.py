import os

from dotenv import load_dotenv
from openai import OpenAI

from .prompts import system_prompt
from .tools import TOOLS, run_tool

load_dotenv()


def generate_reply(history, call):
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ["OPENROUTER_API_KEY"],
        timeout=8,  # seconds; a caller is waiting on the line
        max_retries=1,
    )
    messages = [{"role": "system", "content": system_prompt()}, *history]

    for _ in range(3):
        message = client.chat.completions.create(
            model=os.environ["LLM_MODEL"], messages=messages, tools=TOOLS
        ).choices[0].message

        if not message.tool_calls:
            return message.content

        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [t.model_dump() for t in message.tool_calls],
        })
        for tool_call in message.tool_calls:
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": run_tool(call, tool_call.function.name, tool_call.function.arguments),
            })

    return "Sorry, something went wrong. Please try again."