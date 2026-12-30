from unittest.mock import patch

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

class DemoAccessTests(TestCase):
    def test_demo_reads_real_calls_only_when_enabled(self):
        demo = User.objects.create_user(username="demo", email="d@example.com", is_approved=True)
        staff = User.objects.create_user(username="s", email="s@example.com", is_approved=True)
        lead = Lead.objects.create(phone="+919876543210")
        call = Call.objects.create(lead=lead, call_sid="LIVE1")
        case = Escalation.objects.create(call=call, reason="payment", counsellor=staff, status="assigned")
        self.client.force_login(demo)

        with patch.dict("os.environ", {"DEMO_SEES_LIVE_CALLS": "False"}):
            self.assertEqual(self.client.get("/api/escalations/").json()["cases"], [])

        with patch.dict("os.environ", {"DEMO_SEES_LIVE_CALLS": "True"}):
            seen = self.client.get("/api/escalations/").json()["cases"][0]
            self.assertEqual(seen["phone"], "******3210")
            self.assertEqual(seen["counsellor"], "a counsellor")
            self.assertFalse(seen["can_resolve"])
            self.assertEqual(len(self.client.get("/api/calls/").json()["calls"]), 1)
            response = self.client.post(f"/api/escalations/{case.id}/resolve/")
            self.assertEqual(response.status_code, 404)


class DashboardApiTests(TestCase):
    def test_counsellor_sees_only_own_cases(self):
        me = User.objects.create_user(username="me", email="me@example.com", is_approved=True)
        other = User.objects.create_user(username="other", email="o@example.com", is_approved=True)
        lead = Lead.objects.create(phone="+919876543210")
        call = Call.objects.create(lead=lead, call_sid="API1")
        for user in (me, other):
            Escalation.objects.create(call=call, reason="payment", counsellor=user)

        self.client.force_login(me)
        cases = self.client.get("/api/escalations/").json()["cases"]

        self.assertEqual(len(cases), 1)
        self.assertEqual(cases[0]["phone"], "******3210")
    def test_assigned_counsellor_gets_full_number(self):
        me = User.objects.create_user(username="me", email="me@example.com", is_approved=True)
        lead = Lead.objects.create(phone="+919876543210")
        call = Call.objects.create(lead=lead, call_sid="API2")
        Escalation.objects.create(call=call, reason="payment", counsellor=me, status="assigned")

        self.client.force_login(me)
        cases = self.client.get("/api/escalations/").json()["cases"]

        self.assertEqual(cases[0]["phone"], "+919876543210")


class StudentListTests(TestCase):
    def test_counsellor_sees_own_students_with_chat(self):
        me = User.objects.create_user(username="me", email="me@example.com", is_approved=True)
        for number, counsellor in (("+919876543210", me), ("+919000000000", None)):
            call = Call.objects.create(lead=Lead.objects.create(phone=number), call_sid=number, summary="Note")
            call.messages.create(speaker="caller", text="Hi")
            Escalation.objects.create(call=call, reason="payment", counsellor=counsellor, status="assigned")

        self.client.force_login(me)
        found = self.client.get("/api/students/").json()["students"]

        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["phone"], "+919876543210")
        self.assertEqual(found[0]["calls"][0]["summary"], "Note")
        self.assertEqual(found[0]["calls"][0]["messages"][0]["text"], "Hi")
