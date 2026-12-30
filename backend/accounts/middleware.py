from django.http import HttpResponseForbidden

# The demo login is shared with judges, so only sign in and sign out are allowed
ALLOWED = ("/accounts/login/", "/accounts/logout/")


class ProtectDemoAccount:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        if (path.startswith("/accounts/") and not path.startswith(ALLOWED)
                and request.user.is_authenticated and request.user.username == "demo"):
            return HttpResponseForbidden("The demo account cannot be changed.")
        return self.get_response(request)
