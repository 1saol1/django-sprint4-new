from django.core.paginator import Paginator
from django.db.models import Count
from django.utils import timezone

from blog.models import Post

from .constants import POSTS_BY_PAGE


def get_published_posts(posts=Post.objects):
    return (
        posts.select_related("author", "category", "location")
        .annotate(comment_count=Count("comments"))
        .filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now()
        )
    )


def paginate(request, queryset):
    paginator = Paginator(queryset, POSTS_BY_PAGE)
    page_number = request.GET.get("page")
    return paginator.get_page(page_number)
