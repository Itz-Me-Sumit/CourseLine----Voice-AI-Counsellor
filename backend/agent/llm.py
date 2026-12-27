import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from .prompts import system_prompt
from .tools import TOOLS, escalate_to_human

from .tools import TOOLS, run_tool
import json

load_dotenv()

args = json.loads(...)



def generate_reply(history, call):
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ["OPENROUTER_API_KEY"],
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
            args = json.loads(tool_call.function.arguments)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": run_tool(call, tool_call.function.name, tool_call.function.arguments),
            })

    return "Sorry, something went wrong. Please try again."