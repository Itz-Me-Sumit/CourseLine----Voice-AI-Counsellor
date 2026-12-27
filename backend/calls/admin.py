from django.contrib import admin

from .models import Call, Escalation, Lead, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("phone", "name", "course", "interest")
    list_filter = ("interest",)


@admin.register(Call)
class CallAdmin(admin.ModelAdmin):
    list_display = ("call_sid", "lead", "started_at")
    inlines = [MessageInline]


@admin.register(Escalation)
class EscalationAdmin(admin.ModelAdmin):
    list_display = ("call", "reason", "status", "counsellor", "created_at")
    list_filter = ("status", "reason")