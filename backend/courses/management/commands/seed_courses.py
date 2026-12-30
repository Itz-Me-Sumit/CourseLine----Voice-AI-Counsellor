from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from courses.models import Course

# name, category, level, fees, weeks, start (days from today), description, skills, audience, guidance
COURSES = [
    ("Python Foundations", "programming", "beginner", 4999, 8, 12,
     "Python from zero with small projects.",
     "Variables, loops, functions, data structures, files, OOP basics",
     "Students and beginners with no coding experience", "Only basic computer use is needed."),
    ("MERN Full Stack", "programming", "learner", 14999, 24, -30,
     "Build full web applications with projects.", "MongoDB, Express, React, Node, REST APIs, deployment",
     "Learners who know basic JavaScript", "Practise HTML, CSS and JavaScript first."),
    ("Java Advanced", "programming", "experienced", 9999, 12, -120,
     "Advanced Java concepts.", "Collections, multithreading, JDBC, Spring basics",
     "Developers who already write Java", "Core Java is required."),
    ("SSC-CGL Complete", "govt_exam", "beginner", 7999, 32, -215,
     "Full syllabus preparation with mock tests.",
     "Quantitative aptitude, reasoning, English, general awareness",
     "Graduates preparing for SSC CGL", "Give one mock test every week."),
    ("UPSC Prelims Foundation", "govt_exam", "beginner", 18999, 40, 25,
     "Foundation for the Civil Services Preliminary exam.",
     "History, geography, polity, economy, environment, current affairs, CSAT",
     "Students and graduates planning for civil services",
     "Read a newspaper daily and start with NCERT books."),
    ("NEET Biology Crash Course", "medical", "learner", 6999, 12, 7,
     "Focused Biology revision for NEET.", "Botany, zoology, genetics, human physiology, practice tests",
     "Class 12 students and repeat aspirants", "Finish NCERT Biology once before joining."),
    ("Yoga and Wellness Basics", "health", "beginner", 1999, 6, -10,
     "Daily yoga and healthy habits.", "Asanas, breathing, posture, sleep and routine",
     "Anyone who wants a healthier routine", "Ask a doctor first if you have a health condition."),
    ("Communication and Interview Skills", "soft_skills", "learner", 2999, 6, 18,
     "Speak with confidence and prepare for interviews.",
     "Spoken communication, group discussion, resume, mock interviews",
     "Students and job seekers", "Keep your resume ready."),
]


class Command(BaseCommand):
    help = "Add sample courses that do not exist yet."

    def handle(self, *args, **options):
        today = timezone.localdate()
        for name, category, level, fees, weeks, start, description, skills, audience, guidance in COURSES:
            Course.objects.get_or_create(
                name=name,
                defaults={
                    "category": category, "level": level, "fees": fees, "duration_weeks": weeks,
                    "next_batch_date": today + timedelta(days=start), "description": description,
                    "skills": skills, "audience": audience, "guidance": guidance, "is_active": True,
                },
            )
        self.stdout.write(self.style.SUCCESS("Courses saved."))
