from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect

DASHBOARD_URL = "http://127.0.0.1:5173/"


@login_required
def me(request):
    if not request.user.is_approved:
        return HttpResponse("Your account is waiting for admin approval.")
    return redirect(DASHBOARD_URL)