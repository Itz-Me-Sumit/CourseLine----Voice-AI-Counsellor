from django.core.management.base import BaseCommand

from courses.models import Course

# name, category, level, fees, weeks, is_active, description
COURSES = [
    ("Python Foundations", "programming", "beginner", 4999, 8, True,
     "Python basics with small projects."),
    ("MERN Full Stack", "programming", "learner", 14999, 24, True,
     "MongoDB, Express, React and Node with projects."),
    ("Java Advanced", "programming", "experienced", 9999, 12, False,
     "Advanced Java concepts."),
    ("SSC-CGL Complete", "govt_exam", "beginner", 7999, 32, True,
     "Full syllabus preparation with mock tests."),
]


class Command(BaseCommand):
    help = "Add or update sample courses."

    def handle(self, *args, **options):
        for name, category, level, fees, weeks, active, description in COURSES:
            Course.objects.update_or_create(
                name=name,
                defaults={
                    "category": category,
                    "level": level,
                    "fees": fees,
                    "duration_weeks": weeks,
                    "is_active": active,
                    "description": description,
                },
            )
        self.stdout.write(self.style.SUCCESS("Courses saved."))