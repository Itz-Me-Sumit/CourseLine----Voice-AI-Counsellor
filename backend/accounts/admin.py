from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User
from calls.services import assign_waiting

import os

from django.contrib import messages
from django.core.mail import send_mail


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_approved", "is_available")
    list_filter = ("role", "is_approved", "is_available")
    fieldsets = UserAdmin.fieldsets + (
        ("Counsellor settings", {
            "fields": ("role", "is_approved", "is_available", "max_open_cases"),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (("Email", {"fields": ("email",)}),)

    def save_model(self, request, obj, form, change):
        newly_approved = obj.is_approved and "is_approved" in form.changed_data
        super().save_model(request, obj, form, change)
        assign_waiting()
        if newly_approved:
            try:
                send_mail(
                    "Your CourseLine counsellor account is approved",
                    f"You can now sign in: {os.environ['SITE_URL']}/accounts/login/",
                    None,
                    [obj.email],
                )
                messages.success(request, f"Approval mail sent to {obj.email}.")
            except OSError:
                messages.warning(request, "User saved, but the mail could not be sent.")