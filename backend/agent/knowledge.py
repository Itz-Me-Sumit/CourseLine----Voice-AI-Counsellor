from django.utils import timezone

from courses.models import Course

# Courses a caller can still join are listed first
ORDER = ["starting_soon", "running", "date_not_announced", "ending_soon", "completed"]


def spoken(date):
    return f"{date.day} {date:%B %Y}"


def schedule(course):
    status = course.status
    if status == "starting_soon":
        return f"starting soon on {spoken(course.next_batch_date)}"
    if status == "running":
        return f"running now, started on {spoken(course.next_batch_date)}"
    if status == "ending_soon":
        return f"ending soon on {spoken(course.last_day)}"
    if status == "completed":
        return f"already ended on {spoken(course.last_day)}"
    return "start date not announced"


def course_catalog():
    """Short list of active courses for the LLM."""
    courses = sorted(
        Course.objects.filter(is_active=True),
        key=lambda c: (ORDER.index(c.status), c.next_batch_date or timezone.localdate()),
    )
    lines = [
        f"- {c.name} | {c.get_category_display()} | level: {c.get_level_display()} | "
        f"fees: {int(c.fees)} rupees | {c.duration_weeks} weeks | {schedule(c)} | "
        f"recordings: {'yes' if c.has_recordings else 'no'} | {c.description.split('. ')[0]}"
        for c in courses
    ]
    return "\n".join(lines) or "No courses are available right now."


def course_details(name):
    """Full information about one course."""
    course = Course.objects.filter(name__iexact=name.strip(), is_active=True).first()
    if course is None:
        return "No course with this name."
    return (
        f"About: {course.description or 'not listed'}\n"
        f"Topics: {course.skills or 'not listed'}\n"
        f"For: {course.audience or 'not listed'}\n"
        f"Advice for students: {course.guidance or 'not listed'}\n"
        f"Language: {course.language}"
    )
