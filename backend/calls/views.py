from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from accounts.models import User

from .models import Escalation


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