from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ROLES
from .models import User


@login_required
def me(request):
    user = request.user
    if user.is_approved:
        return redirect(settings.DASHBOARD_URL)

    # Google sign up skips the role field, so it is asked here
    role = request.POST.get("role")
    if role in dict(ROLES) and not user.role_chosen and user.role != User.Role.ADMIN:
        user.role = role
        user.role_chosen = True
        user.save(update_fields=["role", "role_chosen"])
        return redirect("/me/")
    return render(request, "waiting.html", {"roles": ROLES})
