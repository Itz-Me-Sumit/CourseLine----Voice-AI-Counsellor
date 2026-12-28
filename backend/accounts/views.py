from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render


@login_required
def me(request):
    if not request.user.is_approved:
        return render(request, "waiting.html")
    return redirect(settings.DASHBOARD_URL)