from django.core.paginator import Paginator
from django.db.models import Count
from django.utils import timezone

from blog.models import Post

from .constants import POSTS_BY_PAGE


def get_published_posts(posts=Post.objects,
                        is_author=False, annotate_comments=True):

    if annotate_comments:
        posts = posts.annotate(comment_count=Count("comments"))

    posts = posts.select_related("author", "category", "location")

    if not is_author:
        posts = posts.filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now()
        )
        
    return posts.order_by("-pub_date")


def paginate(request, queryset, per_page=POSTS_BY_PAGE):
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get("page")
    return paginator.get_page(page_number)
