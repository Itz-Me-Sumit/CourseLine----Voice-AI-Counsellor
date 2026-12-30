import json

from calls.models import Escalation, Lead
from calls.services import assign_counsellor
from courses.models import Course

from .knowledge import course_details


def tool(name, description, properties, required=()):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(required),
            },
        },
    }


TEXT = {"type": "string"}

TOOLS = [
    tool(
        "get_course_details",
        "Get topics, who it is for, advice and language of one course.",
        {"course": {"type": "string", "description": "Exact course name"}},
        required=("course",),
    ),
    tool(
        "escalate_to_human",
        "Hand the caller to a human counsellor.",
        {
            "reason": {"type": "string", "enum": Escalation.Reason.values},
            "name": TEXT,
            "summary": {
                "type": "string",
                "description": "Two sentences for the counsellor about what the caller wants",
            },
        },
        required=("reason", "name", "summary"),
    ),
    tool(
        "save_lead_details",
        "Save what the caller has told you. Send only known fields.",
        {
            "name": TEXT,
            "goal": TEXT,
            "level": {"type": "string", "enum": Course.Level.values},
            "budget": {"type": "number"},
            "course": {"type": "string", "description": "Exact course name"},
            "interest": {"type": "string", "enum": Lead.Interest.values},
        },
    ),
]


def escalate_to_human(call, reason, name, summary=""):
    if reason not in Escalation.Reason.values:
        return "Invalid reason."

    call.lead.name = name[:150]
    call.lead.save(update_fields=["name"])
    call.summary = summary[:500]
    call.save(update_fields=["summary"])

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


def get_course_details(call, course):
    return course_details(course)


HANDLERS = {
    "get_course_details": get_course_details,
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
