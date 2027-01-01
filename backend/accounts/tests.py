from django.core import mail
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


class RoleRequestTests(TestCase):
    def test_sign_up_saves_the_role(self):
        self.client.post("/accounts/signup/", {
            "email": "n@example.com", "username": "newbie", "role": "manager",
            "password1": "Str0ng-pass-123", "password2": "Str0ng-pass-123",
        })
        user = User.objects.get(username="newbie")
        self.assertEqual((user.role, user.role_chosen, user.is_approved), ("manager", True, False))

    def test_role_is_asked_after_google_sign_up_and_admin_is_not_allowed(self):
        user = User.objects.create_user(username="g", email="g@example.com")
        self.client.force_login(user)
        self.client.post("/me/", {"role": "admin"})
        self.assertContains(self.client.get("/me/"), "Which role")
        self.client.post("/me/", {"role": "manager"})
        user.refresh_from_db()
        self.assertEqual(user.role, "manager")

    def test_approval_mail_names_the_role(self):
        boss = User.objects.create_user(username="boss", email="b@example.com", role="admin", is_approved=True)
        self.client.force_login(boss)
        self.client.post("/api/team/", {"email": "m@example.com", "role": "manager"}, content_type="application/json")
        self.assertIn("course manager", mail.outbox[-1].subject)


class DeleteMemberTests(TestCase):
    def test_only_admin_can_delete_and_admin_is_protected(self):
        def make(name, role):
            return User.objects.create_user(username=name, email=f"{name}@x.com", role=role, is_approved=True)
        boss = make("boss", User.Role.ADMIN)
        helper = make("helper", User.Role.COUNSELLOR)
        post = lambda u: self.client.post(f"/api/team/{u.id}/", {"delete": True}, content_type="application/json")

        self.client.force_login(helper)
        self.assertEqual(post(helper).status_code, 403)
        self.client.force_login(boss)
        self.assertEqual(post(boss).status_code, 404)
        self.assertEqual(post(helper).status_code, 200)
        self.assertFalse(User.objects.filter(pk=helper.pk).exists())
