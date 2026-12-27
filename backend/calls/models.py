from django.conf import settings
from django.db import models

from courses.models import Course


class Lead(models.Model):
    """What we know about a caller."""

    class Interest(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    phone = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=150, blank=True)
    goal = models.CharField(max_length=255, blank=True)
    level = models.CharField(max_length=20, choices=Course.Level.choices, blank=True)
    budget = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)
    interest = models.CharField(max_length=10, choices=Interest.choices, default=Interest.LOW)

    def __str__(self):
        return self.name or self.phone


class Call(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="calls")
    call_sid = models.CharField(max_length=64, unique=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    summary = models.TextField(blank=True)


class Message(models.Model):
    """One line of the call transcript."""

    class Speaker(models.TextChoices):
        CALLER = "caller", "Caller"
        AGENT = "agent", "Agent"

    call = models.ForeignKey(Call, on_delete=models.CASCADE, related_name="messages")
    speaker = models.CharField(max_length=10, choices=Speaker.choices)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class Escalation(models.Model):
    class Reason(models.TextChoices):
        PAYMENT = "payment", "Payment problem"
        GUIDANCE = "guidance", "Course guidance"

    class Status(models.TextChoices):
        WAITING = "waiting", "Waiting"
        ASSIGNED = "assigned", "Assigned"
        RESOLVED = "resolved", "Resolved"

    call = models.ForeignKey(Call, on_delete=models.CASCADE, related_name="escalations")
    reason = models.CharField(max_length=20, choices=Reason.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.WAITING)
    counsellor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)