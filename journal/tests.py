import json
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import JournalEntry


class JournalPrivacyTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user("owner", "owner@example.com", "A-safe-pass-123")
        self.other = User.objects.create_user("other", "other@example.com", "A-safe-pass-456")
        self.entry = JournalEntry.objects.create(user=self.owner, title="Private page", content="Only mine", entry_date=date.today())

    def test_anonymous_user_is_redirected(self):
        response = self.client.get(reverse("journal:entry_detail", args=[self.entry.pk]))
        self.assertEqual(response.status_code, 302)

    def test_other_user_cannot_view_entry(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse("journal:entry_detail", args=[self.entry.pk]))
        self.assertEqual(response.status_code, 404)

    def test_owner_can_create_entry(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("journal:entry_create"), {
            "title": "A new leaf", "content": "Today was kind.", "entry_date": date.today(),
            "category": "personal", "mood": "calm", "tags_text": "growth, memories",
        })
        self.assertEqual(response.status_code, 302)
        created = JournalEntry.objects.get(title="A new leaf")
        self.assertEqual(created.user, self.owner)
        self.assertEqual(created.tags.count(), 2)

    def test_locked_entry_accepts_hashed_pin(self):
        self.entry.is_locked = True
        self.entry.save()
        self.owner.profile.set_journal_pin("2468")
        self.owner.profile.save()
        self.client.force_login(self.owner)
        response = self.client.post(reverse("journal:entry_detail", args=[self.entry.pk]), {"secret": "2468"})
        self.assertEqual(response.status_code, 302)
        response = self.client.get(reverse("journal:entry_detail", args=[self.entry.pk]))
        self.assertContains(response, "Only mine")

    @override_settings(OPENAI_API_KEY="")
    def test_prompt_api_has_valid_fallback(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("journal:prompt_api"),
            data=json.dumps({"category": "gratitude", "mood": "happy", "journal_topic": ""}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["prompt"])
        self.assertEqual(payload["is_ai_generated"], False)
