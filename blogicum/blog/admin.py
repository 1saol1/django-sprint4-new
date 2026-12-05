from django.contrib import admin

from blog.models import Category, Comment, Location, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "description",
        "slug",
        "is_published",
        "created_at",
    )
    search_fields = ("title",)
    list_filter = (
        "is_published",
        "created_at",
    )

    fieldsets = (
        "Основная информация",
        {
            "fields": (
                "title",
                "description",
                "slug",
            ),
        },
    )

    readonly_fields = ("created_at",)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "is_published",
        "created_at",
    )
    search_fields = ("name",)
    list_filter = (
        "is_published",
        "created_at",
    )

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": ("name",),
            },
        ),
        (
            "Публикация и категория",
            {
                "fields": ("is_published",),
                "description": "Настройки отображения поста на сайте",
            },
        ),
    )

    readonly_fields = ("created_at",)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "category",
        "location",
        "is_published",
        "created_at",
        "image_tag",
    )
    search_fields = ("title", "text")
    list_filter = ("is_published", "created_at", "category", "location")

    fieldsets = (
        ("Основная информация", {"fields": ("title", "text", "author")}),
        (
            "Публикация и категория",
            {
                "fields": ("category", "location", "is_published"),
                "description": "Настройки отображения поста на сайте",
            },
        ),
        (
            "Изображение",
            {
                "fields": ("image", "image_tag"),
            },
        ),
    )

    readonly_fields = (
        "created_at",
        "image_tag",
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("text", "created_at", "author", "post")
    search_fields = ("text",)
    list_filter = ("created_at",)

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": (
                    "text",
                    "author",
                    "post",
                )
            },
        ),
    )

    readonly_fields = ("created_at",)
