from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect

from django.conf import settings



@login_required
def me(request):
    if not request.user.is_approved:
        return HttpResponse("Your account is waiting for admin approval.")
    return redirect(settings.DASHBOARD_URL)