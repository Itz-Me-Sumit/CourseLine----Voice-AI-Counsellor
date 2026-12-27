from calls.models import Escalation
from calls.services import assign_counsellor

import json

from calls.models import Escalation, Lead
from calls.services import assign_counsellor
from courses.models import Course

TOOLS = [{
    "type": "function",
    "function": {
        "name": "escalate_to_human",
        "description": "Hand the caller to a human counsellor.",
        "parameters": {
            "type": "object",
            "properties": {
                "reason": {"type": "string", "enum": ["payment", "guidance"]},
                "name": {"type": "string", "description": "Caller's name"},
            },
            "required": ["reason", "name"],
        },
    },
}]


TOOLS.append({
    "type": "function",
    "function": {
        "name": "save_lead_details",
        "description": "Save what the caller has told you. Send only known fields.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "goal": {"type": "string"},
                "level": {"type": "string", "enum": Course.Level.values},
                "budget": {"type": "number"},
                "course": {"type": "string", "description": "Exact course name"},
                "interest": {"type": "string", "enum": Lead.Interest.values},
            },
        },
    },
})

def escalate_to_human(call, reason, name):
    if reason not in Escalation.Reason.values:
        return "Invalid reason."

    call.lead.name = name[:150]
    call.lead.save(update_fields=["name"])

    open_cases = call.escalations.filter(reason=reason).exclude(
        status=Escalation.Status.RESOLVED
    )
    case = open_cases.first() or Escalation.objects.create(call=call, reason=reason)

    if case.status == Escalation.Status.WAITING:
        assign_counsellor(case)

    if case.status == Escalation.Status.ASSIGNED:
        return "A counsellor is assigned and will call back."
    return "All counsellors are busy. The request is in the queue."


def save_lead_details(call, name="", goal="", level="", budget=None, course="", interest=""):
    lead = call.lead
    if name:
        lead.name = name[:150]
    if goal:
        lead.goal = goal[:255]
    if level in Course.Level.values:
        lead.level = level
    if interest in Lead.Interest.values:
        lead.interest = interest
    if isinstance(budget, (int, float)) and 0 < budget < 1_000_000:
        lead.budget = budget
    if course:
        match = Course.objects.filter(name__iexact=course, is_active=True).first()
        if match:
            lead.course = match
    lead.save()
    return "Saved."


HANDLERS = {
    "escalate_to_human": escalate_to_human,
    "save_lead_details": save_lead_details,
}


def run_tool(call, tool_name, arguments):
    handler = HANDLERS.get(tool_name)
    if handler is None:
        return "Unknown tool."
    try:
        return handler(call, **json.loads(arguments))
    except (TypeError, ValueError):
        return "Invalid arguments."