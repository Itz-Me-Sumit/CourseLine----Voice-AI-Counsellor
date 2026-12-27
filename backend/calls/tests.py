from django.test import TestCase

from accounts.models import User

from .models import Call, Escalation, Lead
from .services import assign_counsellor, assign_waiting


class AssignmentTests(TestCase):
    def setUp(self):
        for name in ("asha", "ravi"):
            User.objects.create_user(
                username=name, email=f"{name}@example.com",
                is_approved=True, is_available=True, max_open_cases=1,
            )
        lead = Lead.objects.create(phone="+10000000000")
        self.call = Call.objects.create(lead=lead, call_sid="TEST1")

    def new_case(self):
        return Escalation.objects.create(call=self.call, reason="payment")

    def test_rotation_and_waiting_queue(self):
        first, second, third = self.new_case(), self.new_case(), self.new_case()

        a = assign_counsellor(first)
        b = assign_counsellor(second)
        self.assertNotEqual(a, b)
        self.assertIsNone(assign_counsellor(third))

        first.status = Escalation.Status.RESOLVED
        first.save()
        assign_waiting()
        third.refresh_from_db()
        self.assertEqual(third.counsellor, a)