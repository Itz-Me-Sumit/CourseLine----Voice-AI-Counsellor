from django.contrib import admin
from django.urls import include, path

from accounts.views import me
from accounts.api import me_info, team, update_member
from voice.views import incoming_call
from courses.api import course_detail, courses
from courses.api import course_detail, courses

from calls.views import escalations

from calls.views import escalations, resolve_escalation , recent_calls

urlpatterns = [
    path("api/me/", me_info),
    path("api/courses/", courses),
    path("api/courses/<int:course_id>/", course_detail),
    path("api/courses/", courses),
    path("api/courses/<int:course_id>/", course_detail),
    path("api/team/", team),
    path("api/team/<int:user_id>/", update_member),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("me/", me),
    path("voice/incoming/", incoming_call),
    path("api/escalations/", escalations),
    path("api/escalations/<int:case_id>/resolve/", resolve_escalation),
    path("api/calls/", recent_calls),
]