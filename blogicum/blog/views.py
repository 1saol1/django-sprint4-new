from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from blog.models import Category
from blog.service import get_published_posts

from .forms import CommentForm, PostForm, ProfileEditForm
from .models import Comment, Post
from .service import paginate

User = get_user_model()


def index(request):

    posts = get_published_posts()

    page_obj = paginate(request, posts)

    context = {"page_obj": page_obj}
    return render(request, "blog/index.html", context)


def post_detail(request, post_id):

    filters = Q(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now()
    )

    if request.user.is_authenticated:
        filters |= Q(author=request.user)

    post = get_object_or_404(
        Post.objects.select_related("author", "category", "location")
        .filter(filters),
        id=post_id,
    )

    comments = post.comments.select_related("author").all()

    form = CommentForm()

    context = {"post": post, "comments": comments, "form": form}
    return render(request, "blog/detail.html", context)


def category_posts(request, category_slug):
    template = "blog/category.html"
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True)
    posts = get_published_posts(category.posts)

    page_obj = paginate(request, posts)

    context = {"category": category, "page_obj": page_obj}
    return render(request, template, context)


def profile(request, username):
    user = get_object_or_404(User, username=username)

    if request.user == user:
        is_author = True
    else:
        is_author = False

    posts = get_published_posts(posts=user.posts, is_author=is_author)

    page_obj = paginate(request, posts)

    context = {"profile": user, "page_obj": page_obj}
    return render(request, "blog/profile.html", context)


@login_required
def edit_profile(request):
    form = ProfileEditForm(request.POST or None, instance=request.user)

    if form.is_valid():
        form.save()
        return redirect("blog:profile", username=request.user.username)

    return render(request, "blog/edit_profile.html", {"form": form})


@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == "POST":
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("blog:profile", username=request.user.username)

    return render(request, "blog/create.html", {"form": form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)

    if request.method == "POST":
        post.delete()

        return redirect("blog:profile", username=request.user.username)

    form = PostForm(instance=post)

    return render(request, "blog/create.html", {"post": post, "form": form})


def edit_post(request, post_id):

    post = get_object_or_404(Post, id=post_id)

    if request.user != post.author:
        return redirect("blog:post_detail", post_id=post_id)

    form = PostForm(request.POST or None,
                    files=request.FILES or None, instance=post)

    if form.is_valid():
        form.save()
        return redirect("blog:post_detail", post_id=post.id)

    return render(request, "blog/create.html", {"form": form})


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()

            return redirect("blog:post_detail", post_id=post.id)

    return render(request, "blog/comment.html", {"form": form})


@login_required
def edit_comment(request, post_id, comment_id):

    post = get_object_or_404(Post, id=post_id)
    comment = get_object_or_404(Comment, id=comment_id)

    if comment.author != request.user:
        raise Http404("Вы не можете редактировать чужой комментарий")

    form = CommentForm(request.POST or None, instance=comment)

    if form.is_valid():
        form.save()

        return redirect("blog:post_detail", post_id=post_id)

    return render(request,
                  "blog/comment.html", {"comment": comment, "form": form,
                                        "post": post})


@login_required
def delete_comment(request, post_id, comment_id):

    comment = get_object_or_404(Comment, id=comment_id)

    if comment.author != request.user:
        raise Http404("Действие запрещено")

    if request.method == "POST":
        comment.delete()

        return redirect("blog:post_detail", post_id=post_id)

    return render(request, "blog/comment.html", {"comment": comment})
