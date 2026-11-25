import json
import shutil
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from blog.models import Post

SAMPLE_POSTS = Path(__file__).resolve().parents[2] / "sample_posts.json"
# Made-up authors. They have no password, so nobody can log in as them.
AUTHORS = {1: "asha_demo", 2: "vikram_demo"}


class Command(BaseCommand):
    help = "Adds sample authors and posts to an empty blog."

    def handle(self, *args, **options):
        default_picture = Path(settings.MEDIA_ROOT) / "default.jpg"
        if not default_picture.exists():
            default_picture.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(settings.BASE_DIR / "media" / "default.jpg", default_picture)

        if Post.objects.exists():
            self.stdout.write("The blog already has posts; nothing added.")
            return

        authors = {}
        for number, username in AUTHORS.items():
            author, created = User.objects.get_or_create(username=username)
            if created:
                author.set_unusable_password()
                author.save()
            authors[number] = author

        posts = json.loads(SAMPLE_POSTS.read_text(encoding="utf-8"))
        now = timezone.now()
        for age, item in enumerate(reversed(posts)):
            Post.objects.create(
                title=item["title"],
                content=item["content"],
                author=authors[item["user_id"]],
                date_posted=now - timedelta(days=age * 3),
            )
        self.stdout.write(f"Added {len(posts)} sample posts.")
