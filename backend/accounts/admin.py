from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_approved", "is_available")
    list_filter = ("role", "is_approved", "is_available")
    fieldsets = UserAdmin.fieldsets + (
        ("Counsellor settings", {
            "fields": ("role", "is_approved", "is_available", "max_open_cases"),
        }),
    )