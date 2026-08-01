from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class UserProfile(models.Model):
    THEME_CHOICES = [("classic", "Classic cream"), ("sage", "Soft sage"), ("rose", "Dusty rose")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    display_name = models.CharField(max_length=80, blank=True)
    journal_theme = models.CharField(max_length=20, choices=THEME_CHOICES, default="classic")
    daily_prompt_enabled = models.BooleanField(default=True)
    journal_pin_hash = models.CharField(max_length=128, blank=True)

    def set_journal_pin(self, raw_pin):
        self.journal_pin_hash = make_password(raw_pin) if raw_pin else ""

    def check_journal_pin(self, raw_pin):
        return bool(self.journal_pin_hash and check_password(raw_pin, self.journal_pin_hash))

    def __str__(self):
        return self.display_name or self.user.username
