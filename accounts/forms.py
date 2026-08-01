from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    display_name = forms.CharField(max_length=80, label="What should Dearly call you?")

    class Meta:
        model = get_user_model()
        fields = ("username", "email", "display_name", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already uses this email.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["display_name"]
        if commit:
            user.save()
            user.profile.display_name = self.cleaned_data["display_name"]
            user.profile.save(update_fields=["display_name"])
        return user


class ProfileForm(forms.ModelForm):
    journal_pin = forms.CharField(required=False, min_length=4, max_length=12, widget=forms.PasswordInput, help_text="Leave blank to keep your current PIN.")
    remove_pin = forms.BooleanField(required=False)

    class Meta:
        model = UserProfile
        fields = ("display_name", "journal_theme", "daily_prompt_enabled")

    def save(self, commit=True):
        profile = super().save(commit=False)
        pin = self.cleaned_data.get("journal_pin")
        if self.cleaned_data.get("remove_pin"):
            profile.set_journal_pin("")
        elif pin:
            profile.set_journal_pin(pin)
        if commit:
            profile.save()
        return profile
