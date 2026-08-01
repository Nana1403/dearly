from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class RegistrationTests(TestCase):
    def test_registration_hashes_password_and_creates_profile(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "writer", "email": "writer@example.com", "display_name": "Sam",
            "password1": "A-long-safe-pass-928!", "password2": "A-long-safe-pass-928!",
        })
        self.assertRedirects(response, reverse("journal:dashboard"))
        user = get_user_model().objects.get(username="writer")
        self.assertTrue(user.check_password("A-long-safe-pass-928!"))
        self.assertNotEqual(user.password, "A-long-safe-pass-928!")
        self.assertEqual(user.profile.display_name, "Sam")
