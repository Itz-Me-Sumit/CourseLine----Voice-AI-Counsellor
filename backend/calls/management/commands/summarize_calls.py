from django.core.management.base import BaseCommand

from agent.llm import summarize
from calls.models import Call

ROLES = {"caller": "user", "agent": "assistant"}


class Command(BaseCommand):
    help = "Write summaries for old calls that do not have one."

    def handle(self, *args, **options):
        for call in Call.objects.filter(summary="", messages__isnull=False).distinct():
            history = [
                {"role": ROLES[m.speaker], "content": m.text} for m in call.messages.order_by("id")
            ]
            call.summary = summarize(history)
            call.save(update_fields=["summary"])
            self.stdout.write(f"Call {call.id}: {call.summary}")
