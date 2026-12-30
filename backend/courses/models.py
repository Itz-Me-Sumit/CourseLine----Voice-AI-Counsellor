from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

ENDING_SOON_DAYS = 14


class Course(models.Model):
    """A course offered by the company."""

    class Category(models.TextChoices):
        PROGRAMMING = "programming", "Programming and Tech"
        GOVT_EXAM = "govt_exam", "Government Exam"
        MEDICAL = "medical", "Medical"
        HEALTH = "health", "Health and Fitness"
        SOFT_SKILLS = "soft_skills", "Soft Skills"
        FINANCE = "finance", "Finance and Accounting"
        DESIGN = "design", "Design and Creative"
        LANGUAGE = "language", "Languages"
        BUSINESS = "business", "Business and Marketing"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        LEARNER = "learner", "Learner"
        EXPERIENCED = "experienced", "Experienced"

    name = models.CharField(max_length=150, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    level = models.CharField(max_length=20, choices=Level.choices)
    description = models.TextField(blank=True)
    skills = models.TextField(blank=True, help_text="Topics, subjects or skills taught")
    audience = models.TextField(blank=True, help_text="Who this course is for")
    guidance = models.TextField(blank=True, help_text="What a student should know before and during the course")
    language = models.CharField(max_length=50, default="English and Hindi")
    has_recordings = models.BooleanField(default=True)
    fees = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    duration_weeks = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    next_batch_date = models.DateField("start date", null=True, blank=True)
    end_date = models.DateField(null=True, blank=True, help_text="Left empty: start date plus duration")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def clean(self):
        if self.end_date and self.next_batch_date and self.end_date < self.next_batch_date:
            raise ValidationError({"end_date": "End date cannot be before the start date."})

    @property
    def last_day(self):
        if self.end_date or not self.next_batch_date:
            return self.end_date
        return self.next_batch_date + timedelta(weeks=self.duration_weeks, days=-1)

    @property
    def status(self):
        """Worked out from today's date, so it changes on its own."""
        today = timezone.localdate()
        if self.last_day and self.last_day < today:
            return "completed"
        if not self.next_batch_date:
            return "date_not_announced"
        if self.next_batch_date > today:
            return "starting_soon"
        if (self.last_day - today).days < ENDING_SOON_DAYS:
            return "ending_soon"
        return "running"
