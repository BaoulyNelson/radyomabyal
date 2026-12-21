import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class GoogleProfilePhotoTests(TestCase):
    def test_google_photo_url_is_avatar_fallback(self):
        user = User.objects.create_user(username="reader", email="reader@example.com")
        profile = user.profile
        profile.photo_google_url = "https://lh3.googleusercontent.com/example"

        self.assertEqual(profile.get_avatar_url(), profile.photo_google_url)

    def test_profile_displays_google_photo(self):
        user = User.objects.create_user(username="reader", email="reader@example.com")
        photo_url = "https://lh3.googleusercontent.com/example"
        user.profile.photo_google_url = photo_url
        user.profile.save()
        self.client.force_login(user)

        response = self.client.get(reverse("comptes:profile"))

        self.assertContains(response, f'src="{photo_url}"')

    @patch("applications.comptes.views.id_token.verify_oauth2_token")
    def test_google_one_tap_saves_profile_picture(self, verify_token):
        user = User.objects.create_user(
            username="reader", email="reader@example.com"
        )
        verify_token.return_value = {
            "email": user.email,
            "given_name": "Reader",
            "family_name": "Example",
            "picture": "https://lh3.googleusercontent.com/example",
        }

        response = self.client.post(
            reverse("comptes:google_onetap"),
            data=json.dumps({"credential": "verified-token"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        user.profile.refresh_from_db()
        self.assertEqual(
            user.profile.photo_google_url,
            "https://lh3.googleusercontent.com/example",
        )

    def test_uploaded_photo_takes_precedence_over_google_photo(self):
        user = User.objects.create_user(username="reader", email="reader@example.com")
        profile = user.profile
        profile.photo_profil = "avatars/local-photo.jpg"
        profile.photo_google_url = "https://lh3.googleusercontent.com/example"

        self.assertEqual(profile.get_avatar_url(), "/media/avatars/local-photo.jpg")
