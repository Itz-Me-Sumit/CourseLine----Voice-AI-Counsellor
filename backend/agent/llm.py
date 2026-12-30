import os
import re
from functools import lru_cache

from dotenv import load_dotenv
from openai import OpenAI

from .prompts import CAPTURE_RULES, system_prompt
from .knowledge import course_catalog
from .tools import TOOLS, run_tool

load_dotenv()

# Lead details are saved after the reply, so the caller does not wait for them
REPLY_TOOLS = [t for t in TOOLS if t["function"]["name"] != "save_lead_details"]
CAPTURE_TOOLS = [t for t in TOOLS if t["function"]["name"] == "save_lead_details"]


# A spoken promise of a handover, which is only true after the tool has run
HANDOVER = re.compile(
    r"\b(i will|i'll|i am|i'm|let me)\s+(now\s+)?(connect|transfer)|please hold|counsellor will (call|contact)",
    re.IGNORECASE,
)
ASK_AGAIN = "Please tell me your name and the problem, so I can inform a counsellor."


@lru_cache
def get_client():
    """One shared client keeps the connection open between replies."""
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ["OPENROUTER_API_KEY"],
        timeout=8,  # seconds; a caller is waiting on the line
        max_retries=1,
    )


def save_details(history, call):
    """Read the conversation so far and store what the caller has shared."""
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    message = get_client().chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[
            {"role": "system", "content": f"{CAPTURE_RULES}\n{course_catalog()}"},
            {"role": "user", "content": transcript},
        ],
        tools=CAPTURE_TOOLS,
    ).choices[0].message

    for tool_call in message.tool_calls or []:
        run_tool(call, tool_call.function.name, tool_call.function.arguments)


def summarize(history):
    """Short note about one call for the counsellor."""
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    message = get_client().chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[
            {"role": "system", "content": (
                "Summarize this phone call for a human counsellor in at most three short sentences: "
                "what the caller asked, what they were told, and what still needs follow up. "
                "Use only what is in the call. Plain text."
            )},
            {"role": "user", "content": transcript},
        ],
    ).choices[0].message
    return (message.content or "").strip()


def generate_reply(history, call):
    client = get_client()
    messages = [{"role": "system", "content": system_prompt()}, *history]

    for _ in range(3):
        message = client.chat.completions.create(
            model=os.environ["LLM_MODEL"], messages=messages, tools=REPLY_TOOLS
        ).choices[0].message

        if not message.tool_calls:
            reply = message.content or ""
            if not HANDOVER.search(reply) or call.escalations.exists():
                return reply
            messages.append({
                "role": "system",
                "content": "No counsellor has been informed yet. Call escalate_to_human now, "
                           "or ask for the missing name.",
            })
            continue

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

    return ASK_AGAIN
