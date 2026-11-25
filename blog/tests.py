from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Post

PASSWORD = "test-only-Passw0rd"


class PublicPagesTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_sample_data_is_added_once(self):
        count = Post.objects.count()
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Post.objects.count(), count)
        self.assertGreater(count, 20)
        self.assertFalse(any(u.has_usable_password() for u in User.objects.all()))

    def test_pages_load(self):
        post = Post.objects.first()
        for url in [
            reverse("blog-home"),
            reverse("blog-home") + "?page=2",
            reverse("blog-about"),
            reverse("post-detail", args=[post.pk]),
            reverse("user-posts", args=[post.author.username]),
            reverse("login"),
            reverse("user-register"),
            "/media/default.jpg",
            "/static/blog/main.css",
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_missing_pages(self):
        self.assertEqual(self.client.get("/post/9999/").status_code, 404)
        self.assertEqual(self.client.get("/user/nobody/").status_code, 404)


class PostTest(TestCase):
    def setUp(self):
        self.author = User.objects.create_user("author", "a@example.com", PASSWORD)
        self.other = User.objects.create_user("other", "o@example.com", PASSWORD)
        self.post = Post.objects.create(title="Mine", content="Text", author=self.author)

    def test_writing_needs_a_login(self):
        for url in [reverse("post-create"), reverse("post-update", args=[self.post.pk])]:
            self.assertIn(reverse("login"), self.client.get(url).url)

    def test_author_can_create_edit_and_delete(self):
        self.client.force_login(self.author)
        self.client.post(reverse("post-create"), {"title": "New", "content": "Body"})
        new = Post.objects.get(title="New")
        self.assertEqual(new.author, self.author)
        self.client.post(reverse("post-update", args=[new.pk]), {"title": "Edited", "content": "Body"})
        new.refresh_from_db()
        self.assertEqual(new.title, "Edited")
        self.client.post(reverse("post-delete", args=[new.pk]))
        self.assertFalse(Post.objects.filter(pk=new.pk).exists())

    def test_others_cannot_edit_or_delete(self):
        self.client.force_login(self.other)
        for name in ("post-update", "post-delete"):
            url = reverse(name, args=[self.post.pk])
            self.assertEqual(self.client.post(url, {"title": "x", "content": "x"}).status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Mine")


class EmailSummaryTest(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("boss", "boss@example.com", PASSWORD, is_staff=True)
        Post.objects.create(title="One", content="Text", author=self.staff)

    def test_only_staff_can_open_or_send(self):
        url = reverse("email-summary")
        self.assertEqual(self.client.post(url).status_code, 302)
        self.client.force_login(User.objects.create_user("plain", "p@example.com", PASSWORD))
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_staff_gets_the_summary(self):
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse("email-summary")), "boss")
        self.assertEqual(len(mail.outbox), 0)  # opening the page sends nothing
        self.client.post(reverse("email-summary"))
        self.assertEqual(mail.outbox[0].to, ["boss@example.com"])
        self.assertIn("Total", mail.outbox[0].body)
