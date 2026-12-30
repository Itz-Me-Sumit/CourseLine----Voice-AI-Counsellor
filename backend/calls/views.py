import os

from django.contrib.auth.decorators import login_required
from django.db.models import Max
from django.http import JsonResponse

from accounts.models import User

from .models import Escalation


from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from .models import Call, Escalation, Lead

from .services import assign_waiting


def demo_sees_live(user):
    """Judges' demo login may read real calls while this setting is on."""
    return user.username == "demo" and os.environ.get("DEMO_SEES_LIVE_CALLS") == "True"


def sees_all(user):
    return user.role == User.Role.ADMIN or demo_sees_live(user)


def mask(phone):
    return "******" + phone[-4:]


def case_data(case, user):
    assigned = case.status == Escalation.Status.ASSIGNED
    counsellor = case.counsellor.email if case.counsellor else None
    if counsellor and demo_sees_live(user) and case.counsellor != user:
        counsellor = "a counsellor"
    return {
        "id": case.id,
        "name": case.call.lead.name,
        "phone": case.call.lead.phone if assigned and case.counsellor == user else mask(case.call.lead.phone),
        "reason": case.get_reason_display(),
        "status": case.status,
        "summary": case.call.summary,
        "counsellor": counsellor,
        "can_resolve": assigned and (user.role == User.Role.ADMIN or case.counsellor == user),
    }


@login_required
def escalations(request):
    if not request.user.is_approved:
        return JsonResponse({"error": "Not approved"}, status=403)

    cases = Escalation.objects.select_related("call__lead", "counsellor")
    if not sees_all(request.user):
        cases = cases.filter(counsellor=request.user)

    data = [case_data(case, request.user) for case in cases.order_by("-created_at")]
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


@login_required
def students(request):
    """One entry per caller, with cases, call summaries and transcripts."""
    user = request.user
    if not user.is_approved:
        return JsonResponse({"error": "Not approved"}, status=403)

    leads = Lead.objects.select_related("course")
    if not sees_all(user):
        own = Escalation.objects.filter(counsellor=user).values("call__lead_id")
        leads = leads.filter(id__in=own)
    leads = (
        leads.annotate(last_call=Max("calls__started_at"))
        .filter(last_call__isnull=False)
        .prefetch_related("calls__messages", "calls__escalations__counsellor")
        .order_by("-last_call")[:50]
    )

    data = []
    for lead in leads:
        calls = sorted(lead.calls.all(), key=lambda c: c.started_at, reverse=True)
        cases = []
        for call in calls:
            for case in call.escalations.all():
                if sees_all(user) or case.counsellor == user:
                    call.lead = lead
                    case.call = call
                    cases.append(case_data(case, user))
        own_open = any(c["phone"] == lead.phone for c in cases)
        data.append({
            "id": lead.id,
            "name": lead.name,
            "phone": lead.phone if own_open else mask(lead.phone),
            "goal": lead.goal,
            "course": lead.course.name if lead.course else None,
            "interest": lead.interest,
            "cases": cases,
            "calls": [
                {
                    "id": call.id,
                    "started_at": call.started_at,
                    "summary": call.summary,
                    "messages": [
                        {"id": m.id, "speaker": m.speaker, "text": m.text}
                        for m in sorted(call.messages.all(), key=lambda m: m.id)
                    ],
                }
                for call in calls[:5]
            ],
        })
    return JsonResponse({"students": data})
