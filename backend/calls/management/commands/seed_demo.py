import os

from django.core.management.base import BaseCommand

from accounts.models import User
from calls.models import Call, Escalation, Lead, Message
from courses.models import Course


class Command(BaseCommand):
    help = "Create or reset the demo counsellor and sample cases."

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(
            username="demo", defaults={"email": os.environ["DEMO_EMAIL"]}
        )
        user.set_password(os.environ["DEMO_PASSWORD"])
        user.email = os.environ["DEMO_EMAIL"]
        user.is_approved = True
        user.is_available = False  # real cases must never go to the demo user
        user.save()

        Call.objects.filter(call_sid__startswith="DEMO-").delete()
        lead, _ = Lead.objects.update_or_create(
            phone="+910000000101",
            defaults={
                "name": "Sample Student",
                "interest": "high",
                "course": Course.objects.filter(name="Python Foundations").first(),
            },
        )
        call = Call.objects.create(
            lead=lead,
            call_sid="DEMO-1",
            summary="Wants to join Python Foundations. The fee payment failed.",
        )
        Message.objects.create(call=call, speaker="caller", text="My payment failed.")
        Message.objects.create(call=call, speaker="agent", text="May I know your name?")
        Escalation.objects.create(
            call=call, reason="payment", counsellor=user, status="assigned"
        )
        self.stdout.write(self.style.SUCCESS("Demo data ready."))