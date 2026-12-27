from calls.models import Escalation
from calls.services import assign_counsellor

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