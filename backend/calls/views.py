import os

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from accounts.models import User

from .models import Escalation


from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from .models import Call, Escalation

from .services import assign_waiting


def demo_sees_live(user):
    """Judges' demo login may read real calls while this setting is on."""
    return user.username == "demo" and os.environ.get("DEMO_SEES_LIVE_CALLS") == "True"


def sees_all(user):
    return user.role == User.Role.ADMIN or demo_sees_live(user)


def mask(phone):
    return "******" + phone[-4:]


@login_required
def escalations(request):
    if not request.user.is_approved:
        return JsonResponse({"error": "Not approved"}, status=403)

    cases = Escalation.objects.select_related("call__lead", "counsellor")
    if not sees_all(request.user):
        cases = cases.filter(counsellor=request.user)

    data = [
        {
            "id": case.id,
            "name": case.call.lead.name,
            "phone": case.call.lead.phone
            if case.counsellor == request.user and case.status == Escalation.Status.ASSIGNED
            else mask(case.call.lead.phone),
            "reason": case.get_reason_display(),
            "status": case.status,
            "summary": case.call.summary,
            "counsellor": None
            if not case.counsellor
            else "a counsellor"
            if demo_sees_live(request.user) and case.counsellor != request.user
            else case.counsellor.email,
            "can_resolve": case.status == Escalation.Status.ASSIGNED
            and (request.user.role == User.Role.ADMIN or case.counsellor == request.user),
        }
        for case in cases.order_by("-created_at")
    ]
    return JsonResponse({"cases": data})


@login_required
@require_POST
def resolve_escalation(request, case_id):
    if not request.user.is_approved:
        return JsonResponse({"error": "Not approved"}, status=403)

    cases = Escalation.objects.filter(status=Escalation.Status.ASSIGNED)
    if request.user.role != User.Role.ADMIN:
        cases = cases.filter(counsellor=request.user)

    case = get_object_or_404(cases, pk=case_id)
    case.status = Escalation.Status.RESOLVED
    case.save(update_fields=["status"])
    assign_waiting()  # a slot is free now
    return JsonResponse({"ok": True})


@login_required
def recent_calls(request):
    if not request.user.is_approved:
        return JsonResponse({"error": "Not approved"}, status=403)

    calls = Call.objects.select_related("lead__course").prefetch_related("messages")
    if not sees_all(request.user):
        calls = calls.filter(escalations__counsellor=request.user).distinct()

    data = [
        {
            "id": call.id,
            "name": call.lead.name,
            "phone": mask(call.lead.phone),
            "course": call.lead.course.name if call.lead.course else None,
            "interest": call.lead.interest,
            "messages": [
                {"id": m.id, "speaker": m.speaker, "text": m.text}
                for m in sorted(call.messages.all(), key=lambda m: m.id)
            ],
        }
        for call in calls.order_by("-started_at")[:3]
    ]
    return JsonResponse({"calls": data})