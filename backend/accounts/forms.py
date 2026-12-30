from django import forms

from .models import User

# Admin is never offered: nobody can ask for it
ROLES = [(User.Role.COUNSELLOR.value, "Counsellor"), (User.Role.MANAGER.value, "Course manager")]


class SignupForm(forms.Form):
    """Extra field on the sign up page."""

    role = forms.ChoiceField(label="Register as", choices=ROLES)

    def signup(self, request, user):
        user.role = self.cleaned_data["role"]
        user.role_chosen = True
        user.save()
