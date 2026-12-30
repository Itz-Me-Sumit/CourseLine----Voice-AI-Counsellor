from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from accounts.models import User

from .models import Course


class CourseTests(TestCase):
    def test_status_follows_the_dates(self):
        today = timezone.localdate()
        for start, expected in ((10, "starting_soon"), (-10, "running"), (-50, "ending_soon"), (-90, "completed")):
            course = Course(duration_weeks=8, next_batch_date=today + timedelta(days=start))
            self.assertEqual(course.status, expected)
        self.assertEqual(Course(duration_weeks=8).status, "date_not_announced")

    def test_only_managers_can_add_and_edit(self):
        data = {"name": "Spoken English", "category": "language", "level": "beginner",
                "fees": 2999, "duration_weeks": 6, "language": "Hindi", "is_active": True}
        user = User.objects.create_user(username="m", email="m@example.com", is_approved=True)
        self.client.force_login(user)
        post = lambda url, body: self.client.post(url, body, content_type="application/json")
        self.assertEqual(post("/api/courses/", data).status_code, 403)

        user.role = User.Role.MANAGER
        user.save()
        created = post("/api/courses/", data).json()["course"]
        updated = post(f"/api/courses/{created['id']}/", {"fees": 3499}).json()["course"]
        self.assertEqual((updated["name"], float(updated["fees"])), ("Spoken English", 3499))
        self.assertEqual(post("/api/courses/", {"name": "x"}).status_code, 400)
