import io
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

PASSWORD = "test-only-Passw0rd"


class AccountTest(TestCase):
    def test_register_login_and_logout(self):
        data = {"username": "newbie", "email": "", "password1": PASSWORD, "password2": PASSWORD}
        self.assertRedirects(self.client.post(reverse("user-register"), data), reverse("login"))
        self.assertTrue(User.objects.get(username="newbie").profile)
        login = {"username": "newbie", "password": PASSWORD}
        self.assertRedirects(self.client.post(reverse("login"), login), reverse("blog-home"))
        self.assertContains(self.client.post(reverse("logout")), "logged out")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile_shows_and_saves_details(self):
        user = User.objects.create_user("me", "old@example.com", PASSWORD)
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse("user-profile")), "old@example.com")
        picture = io.BytesIO()
        Image.new("RGB", (20, 20), "red").save(picture, "PNG")
        with tempfile.TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            response = self.client.post(reverse("user-profile"), {
                "username": "me2",
                "email": "new@example.com",
                "image": SimpleUploadedFile("p.png", picture.getvalue(), "image/png"),
            })
            self.assertRedirects(response, reverse("user-profile"), fetch_redirect_response=False)
            user.refresh_from_db()
            self.assertEqual((user.username, user.email), ("me2", "new@example.com"))
            self.assertTrue(user.profile.image.name.startswith("profile_pics/"))

    def test_profile_rejects_bad_input(self):
        User.objects.create_user("taken", "t@example.com", PASSWORD)
        user = User.objects.create_user("me", "me@example.com", PASSWORD)
        self.client.force_login(user)
        response = self.client.post(reverse("user-profile"), {
            "username": "taken",
            "email": "me@example.com",
            "image": SimpleUploadedFile("p.png", b"not a picture", "image/png"),
        })
        self.assertContains(response, "already exists")
        self.assertContains(response, "valid image")
        user.refresh_from_db()
        self.assertEqual(user.username, "me")
