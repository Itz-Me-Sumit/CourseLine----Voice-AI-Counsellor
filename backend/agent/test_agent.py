from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from calls.models import Call, Lead
from courses.models import Course

from .knowledge import course_catalog, course_details
from .llm import ASK_AGAIN, generate_reply


class AgentTests(TestCase):
    def add(self, name, start):
        Course.objects.create(
            name=name, category="programming", level="beginner", fees=100, duration_weeks=8,
            skills="Loops", next_batch_date=timezone.localdate() + timedelta(days=start),
        )

    def test_catalog_lists_joinable_courses_first(self):
        self.add("Old", -200)
        self.add("New", 5)
        catalog = course_catalog()
        self.assertLess(catalog.index("New"), catalog.index("Old"))
        self.assertIn("already ended", catalog)
        self.assertIn("Loops", course_details("new"))

    def test_handover_is_not_claimed_without_the_tool(self):
        message = SimpleNamespace(content="I will connect you to a counsellor.", tool_calls=None)
        response = SimpleNamespace(choices=[SimpleNamespace(message=message)])
        create = lambda **kwargs: response
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        call = Call.objects.create(lead=Lead.objects.create(phone="+910000000009"), call_sid="T1")
        with patch.dict("os.environ", {"LLM_MODEL": "x"}), patch("agent.llm.get_client", lambda: client):
            self.assertEqual(generate_reply([], call), ASK_AGAIN)
