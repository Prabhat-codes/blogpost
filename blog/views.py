from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .models import Post


class PostListView(ListView):
    model = Post
    template_name = "blog/home.html"
    context_object_name = "posts"
    ordering = ["-date_posted"]
    paginate_by = 5


class UserPostListView(ListView):
    model = Post
    template_name = "blog/user_posts.html"
    context_object_name = "posts"
    paginate_by = 5

    def get_queryset(self):
        self.author = get_object_or_404(User, username=self.kwargs["username"])
        return Post.objects.filter(author=self.author).order_by("-date_posted")

    def get_context_data(self, **kwargs):
        return super().get_context_data(author=self.author, **kwargs)


class PostDetailView(DetailView):
    model = Post


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    fields = ["title", "content"]

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class AuthorOnlyMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only the person who wrote a post may change it."""

    def test_func(self):
        return self.get_object().author == self.request.user


class PostUpdateView(AuthorOnlyMixin, UpdateView):
    model = Post
    fields = ["title", "content"]


class PostDeleteView(AuthorOnlyMixin, DeleteView):
    model = Post
    success_url = "/"


def about(request):
    return render(request, "blog/about.html", {"title": "About"})


@staff_member_required(login_url="login")
def email_summary(request):
    """Shows how many posts each author has, and emails that table to the admin who asks."""
    authors = (
        User.objects.annotate(total=Count("post"))
        .filter(total__gt=0)
        .order_by("-total", "username")
    )
    context = {"title": "Summary", "authors": authors, "total": Post.objects.count()}

    if request.method == "POST":
        if not request.user.email:
            messages.warning(request, "Add an email address on your profile first.")
        else:
            html = render_to_string("blog/mail_template.html", context)
            send_mail("Blog summary", strip_tags(html), None, [request.user.email], html_message=html)
            messages.success(request, f"Summary sent to {request.user.email}.")
        return redirect("email-summary")

    return render(request, "blog/email_summary.html", context)
