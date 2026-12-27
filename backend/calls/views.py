from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from accounts.models import User

from .models import Escalation


from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .services import assign_waiting


def mask(phone):
    return "******" + phone[-4:]


@login_required
def escalations(request):
    if not request.user.is_approved:
        return JsonResponse({"error": "Not approved"}, status=403)

    cases = Escalation.objects.select_related("call__lead", "counsellor")
    if request.user.role != User.Role.ADMIN:
        cases = cases.filter(counsellor=request.user)

    data = [
        {
            "id": case.id,
            "name": case.call.lead.name,
            "phone": mask(case.call.lead.phone),
            "reason": case.get_reason_display(),
            "status": case.status,
            "counsellor": case.counsellor.email if case.counsellor else None,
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