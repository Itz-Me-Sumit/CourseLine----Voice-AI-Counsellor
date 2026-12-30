import json

from django.contrib.auth.decorators import login_required
from django.forms import ModelForm, model_to_dict
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods

from accounts.models import User

from .models import Course


class CourseForm(ModelForm):
    class Meta:
        model = Course
        fields = [
            "name", "category", "level", "description", "skills", "audience", "guidance",
            "language", "has_recordings", "fees", "duration_weeks", "next_batch_date",
            "end_date", "is_active",
        ]


def can_manage(user):
    return user.is_approved and user.role in (User.Role.ADMIN, User.Role.MANAGER)


def as_dict(course):
    return {
        "id": course.id,
        **model_to_dict(course, fields=CourseForm.Meta.fields),
        "status": course.status,
        "created_at": course.created_at,
    }


def save(request, course):
    try:
        data = json.loads(request.body)
        current = model_to_dict(course, fields=CourseForm.Meta.fields)
        form = CourseForm({**current, **data}, instance=course)
    except (ValueError, TypeError):
        return JsonResponse({"error": "Invalid data"}, status=400)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    return JsonResponse({"course": as_dict(form.save())})


@login_required
@require_http_methods(["GET", "POST"])
def courses(request):
    if not can_manage(request.user):
        return JsonResponse({"error": "Course managers only"}, status=403)
    if request.method == "POST":
        return save(request, Course())
    return JsonResponse({
        "courses": [as_dict(c) for c in Course.objects.order_by("-created_at")],
        "categories": Course.Category.choices,
        "levels": Course.Level.choices,
    })


@login_required
@require_http_methods(["POST"])
def course_detail(request, course_id):
    if not can_manage(request.user):
        return JsonResponse({"error": "Course managers only"}, status=403)
    return save(request, get_object_or_404(Course, pk=course_id))
