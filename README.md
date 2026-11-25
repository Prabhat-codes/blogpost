# Django Blog

## About

A blogging website built while learning Django. It is for anyone who wants to try it or study a small Django project. People can register, log in, set a profile picture, and write, edit and delete their own posts. Staff can email themselves a summary of posts per author.

**Tech stack:** Python, Django 4.2, SQLite, django-crispy-forms, Bootstrap 4, Pillow and WhiteNoise.

**Live demo:** https://prabhat-django-blog.vercel.app

## Run

You need Python 3.10 to 3.12. In PowerShell:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
$env:DJANGO_DEBUG = "1"
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000. `seed_demo` adds sample posts, and the superuser can use `/admin/` and the Summary page.

Run the tests with `python manage.py test`.

## Settings

All are optional environment variables.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | A long random string. Without it, logins end when the server restarts. |
| `DJANGO_DEBUG` | Set to `1` for local development only. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names. |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | A mail account. Without it, emails are printed in the terminal. |

Never commit passwords or keys.

## About the demo

The demo on Vercel keeps its database in temporary storage. It starts with sample posts, and anything added there is erased when the server restarts. A permanent site needs a hosted database and file storage.
