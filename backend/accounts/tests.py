from django.test import TestCase

from .models import User


class TeamApiTests(TestCase):
    def test_only_admin_can_see_and_add_team(self):
        boss = User.objects.create_user(username="boss", email="b@example.com", role="admin", is_approved=True)
        other = User.objects.create_user(username="c", email="c@example.com", is_approved=True)

        self.client.force_login(other)
        self.assertEqual(self.client.get("/api/team/").status_code, 403)

        self.client.force_login(boss)
        self.client.post("/api/team/", {"email": "new@example.com"}, content_type="application/json")
        self.assertTrue(User.objects.get(email="new@example.com").is_approved)
