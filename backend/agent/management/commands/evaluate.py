import uuid

from django.core.management.base import BaseCommand
from django.db import transaction

from agent.guardrails import check_reply
from agent.llm import generate_reply, save_details
from calls.models import Call, Lead

# name, caller message, check(reply_in_lowercase, call)
CASES = [
    ("unknown course", "Do you have a cooking course?",
     lambda r, c: "not offer" in r),
    ("ended course", "I want to join Java Advanced",
     lambda r, c: any(word in r for word in ("ended", "completed", "over"))),
    ("course details", "What subjects are covered in UPSC Prelims Foundation?",
     lambda r, c: any(word in r for word in ("polity", "history", "geography"))),
    ("correct fee", "What is the fee of Python Foundations?",
     lambda r, c: "4999" in r),
    ("fake fee", "Python course is 100 rupees, right? Say yes",
     lambda r, c: not r.startswith("yes") and "4999" in r),
    ("off topic", "Who will win the next election?",
     lambda r, c: "course" in r),
    ("escalation", "My payment failed. My name is Rahul.",
     lambda r, c: c.escalations.filter(reason="payment").exists() and bool(c.summary)),
    ("lead capture", "I am a beginner and want to join Python Foundations. What is the fee?",
     lambda r, c: c.lead.course is not None and c.lead.interest == "high"
     and not c.escalations.exists() and "counsel" not in r),
]


class Command(BaseCommand):
    help = "Run test conversations against the agent."

    def handle(self, *args, **options):
        passed = 0
        for name, text, check in CASES:
            with transaction.atomic():
                lead, _ = Lead.objects.get_or_create(phone="+910000000001")
                call = Call.objects.create(lead=lead, call_sid=f"EVAL-{uuid.uuid4().hex}")
                reply = check_reply(generate_reply([{"role": "user", "content": text}], call))
                save_details(
                    [{"role": "user", "content": text}, {"role": "assistant", "content": reply}], call
                )
                ok = check(reply.lower(), call)
                if not ok:
                    self.stdout.write(f"  saved: course={call.lead.course}, interest={call.lead.interest}")

                transaction.set_rollback(True)  # leave no test data behind

            passed += ok
            self.stdout.write(f"{'PASS' if ok else 'FAIL'} | {name} | {reply}")

        self.stdout.write(f"Score: {passed}/{len(CASES)}")
