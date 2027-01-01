import json
import os

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie

from calls.models import Escalation
from calls.services import assign_waiting
from courses.api import can_manage

from .models import User


def is_admin(user):
    return user.is_approved and user.role == User.Role.ADMIN


def send_approval_mail(user):
    try:
        send_mail(
            f"Your CourseLine {user.get_role_display().lower()} account is approved",
            f"You have been assigned the {user.get_role_display().lower()} role.\n"
            f"Sign in here: {os.environ['SITE_URL']}/accounts/login/\n"
            "If you do not have a password, use Continue with Google.",
            None,
            [user.email],
        )
        return True
    except OSError:
        return False


@login_required
@ensure_csrf_cookie
def me_info(request):
    user = request.user
    return JsonResponse({
        "email": user.email,
        "is_admin": is_admin(user),
        "can_manage_courses": can_manage(user),
        "is_manager": user.role == User.Role.MANAGER,
    })


def members():
    # The demo account is hidden so it can never be given real callers
    roles = [User.Role.COUNSELLOR, User.Role.MANAGER]
    return User.objects.filter(role__in=roles).exclude(username="demo")


@login_required
def team(request):
    if not is_admin(request.user):
        return JsonResponse({"error": "Admins only"}, status=403)

    if request.method == "POST":  # add a counsellor or course manager by email
        data = json.loads(request.body)
        role = data.get("role", User.Role.COUNSELLOR)
        if role not in (User.Role.COUNSELLOR, User.Role.MANAGER):
            return JsonResponse({"error": "Choose a role"}, status=400)
        email = str(data.get("email", "")).strip().lower()
        try:
            validate_email(email)
        except ValidationError:
            return JsonResponse({"error": "Enter a valid email"}, status=400)
        if len(email) > 150 or User.objects.filter(Q(email__iexact=email) | Q(username=email)).exists():
            return JsonResponse({"error": "This email cannot be added"}, status=400)
        user = User.objects.create_user(
            username=email, email=email, role=role, role_chosen=True, is_approved=True
        )
        return JsonResponse({"mail_sent": send_approval_mail(user)})

    open_count = Count("escalation", filter=Q(escalation__status=Escalation.Status.ASSIGNED))
    data = [
        {
            "id": u.id,
            "email": u.email,
            "role": u.role,
            "approved": u.is_approved,
            "available": u.is_available,
            "limit": u.max_open_cases,
            "open": u.open_cases,
        }
        for u in members()
        .filter(Q(is_approved=True) | Q(role_chosen=True))
        .annotate(open_cases=open_count)
        .order_by("is_approved", "email")
    ]
    return JsonResponse({"team": data})


@login_required
def update_member(request, user_id):
    if request.method != "POST" or not is_admin(request.user):
        return JsonResponse({"error": "Not allowed"}, status=403)

    user = get_object_or_404(members(), pk=user_id)
    data = json.loads(request.body)
    if data.get("delete") is True:  # open cases go back to the queue first
        Escalation.objects.filter(counsellor=user, status=Escalation.Status.ASSIGNED).update(
            counsellor=None, status=Escalation.Status.WAITING
        )
        user.delete()
        assign_waiting()
        return JsonResponse({"deleted": True})

    was_approved = user.is_approved
    for key, field in (("approved", "is_approved"), ("available", "is_available")):
        if isinstance(data.get(key), bool):
            setattr(user, field, data[key])
    limit = data.get("limit")
    if type(limit) is int and 1 <= limit <= 50:
        user.max_open_cases = limit

    if not user.is_approved:  # access removed: their open cases go back to the queue
        user.is_available = False
        Escalation.objects.filter(counsellor=user, status=Escalation.Status.ASSIGNED).update(
            counsellor=None, status=Escalation.Status.WAITING
        )
    user.save()
    assign_waiting()

    mail_sent = send_approval_mail(user) if user.is_approved and not was_approved else None
    return JsonResponse({"mail_sent": mail_sent})
