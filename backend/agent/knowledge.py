from courses.models import Course


def course_catalog():
    """Return active courses as plain text for the LLM."""
    lines = []
    for course in Course.objects.filter(is_active=True):
        batch = course.next_batch_date or "not announced"
        lines.append(
            f"- {course.name} | {course.get_category_display()} | "
            f"level: {course.get_level_display()} | fees: {int(course.fees)} rupees | "
            f"duration: {course.duration_weeks} weeks | next batch: {batch} | "
            f"{course.description}"
        )
    return "\n".join(lines) or "No courses are available right now."