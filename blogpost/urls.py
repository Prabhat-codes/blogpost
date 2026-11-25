from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path
from django.views.static import serve

from users.views import profile, register

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("blog.urls")),
    path("register", register, name="user-register"),
    path("profile", profile, name="user-profile"),
    path("login", auth_views.LoginView.as_view(template_name="users/login.html"), name="login"),
    path("logout", auth_views.LogoutView.as_view(template_name="users/logout.html"), name="logout"),
    # Profile pictures. Django's file server is enough for a small demo.
    re_path(r"^media/(?P<path>.*)$", lambda request, path: serve(request, path, settings.MEDIA_ROOT)),
]
