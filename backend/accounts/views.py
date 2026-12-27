from django.contrib.auth.decorators import login_required
from django.http import HttpResponse


@login_required
def me(request):
    user = request.user
    if not user.is_approved:
        return HttpResponse("Your account is waiting for admin approval.")
    return HttpResponse(f"Welcome, {user.email} ({user.role}).")