from django.db import transaction
from django.db.models import Count, F, Q
from django.utils import timezone

from accounts.models import User

from .models import Escalation


@transaction.atomic
def assign_counsellor(escalation):
    """Give the case to the least busy counsellor, or leave it waiting."""
    ready = User.objects.filter(
        role=User.Role.COUNSELLOR, is_approved=True, is_available=True
    )
    list(ready.select_for_update())  # lock rows so two calls cannot overbook

    counsellor = (
        ready.annotate(
            open_cases=Count(
                "escalation",
                filter=Q(escalation__status=Escalation.Status.ASSIGNED),
            )
        )
        .filter(open_cases__lt=F("max_open_cases"))
        .order_by("open_cases", F("last_assigned_at").asc(nulls_first=True))
        .first()
    )
    if counsellor is None:
        return None

    escalation.counsellor = counsellor
    escalation.status = Escalation.Status.ASSIGNED
    escalation.save(update_fields=["counsellor", "status"])

    counsellor.last_assigned_at = timezone.now()
    counsellor.save(update_fields=["last_assigned_at"])
    return counsellor


def assign_waiting():
    """Assign waiting cases, oldest first (FIFO)."""
    waiting = Escalation.objects.filter(status=Escalation.Status.WAITING)
    for escalation in waiting.order_by("created_at"):
        if assign_counsellor(escalation) is None:
            break