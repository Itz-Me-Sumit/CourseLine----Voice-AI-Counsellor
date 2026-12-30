from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Admin or counsellor. Phone callers do not get accounts."""

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        COUNSELLOR = "counsellor", "Counsellor"
        MANAGER = "manager", "Course manager"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.COUNSELLOR)
    is_approved = models.BooleanField(default=False)
    role_chosen = models.BooleanField(default=False)
    is_available = models.BooleanField(default=False)
    max_open_cases = models.PositiveIntegerField(default=5)
    last_assigned_at = models.DateTimeField(null=True, blank=True)
