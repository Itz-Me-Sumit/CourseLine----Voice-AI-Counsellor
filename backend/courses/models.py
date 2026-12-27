from django.db import models


class Course(models.Model):
    """A course offered by the company."""

    class Category(models.TextChoices):
        PROGRAMMING = "programming", "Programming"
        GOVT_EXAM = "govt_exam", "Government Exam"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        LEARNER = "learner", "Learner"
        EXPERIENCED = "experienced", "Experienced"

    name = models.CharField(max_length=150, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    level = models.CharField(max_length=20, choices=Level.choices)
    description = models.TextField(blank=True)
    fees = models.DecimalField(max_digits=8, decimal_places=2)
    duration_weeks = models.PositiveIntegerField()
    next_batch_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name