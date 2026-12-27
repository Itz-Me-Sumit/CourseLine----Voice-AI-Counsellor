from django.contrib import admin
from django.urls import include, path

from accounts.views import me
from voice.views import incoming_call

from calls.views import escalations

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("me/", me),
    path("voice/incoming/", incoming_call),
    path("api/escalations/", escalations),
    
]