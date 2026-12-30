from django.test import TestCase

from .models import User


class DemoAccountTests(TestCase):
    def test_demo_cannot_change_its_password(self):
        demo = User.objects.create_user(username="demo", email="d@example.com", password="x")
        self.client.force_login(demo)
        self.assertEqual(self.client.get("/accounts/password/change/").status_code, 403)
        self.assertEqual(self.client.get("/accounts/email/").status_code, 403)
        self.assertEqual(self.client.get("/accounts/logout/").status_code, 200)
