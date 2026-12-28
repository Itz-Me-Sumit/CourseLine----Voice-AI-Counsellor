from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User
from calls.services import assign_waiting


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_approved", "is_available")
    list_filter = ("role", "is_approved", "is_available")
    fieldsets = UserAdmin.fieldsets + (
        ("Counsellor settings", {
            "fields": ("role", "is_approved", "is_available", "max_open_cases"),
        }),
    )
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        assign_waiting()  # a newly available counsellor can take waiting cases