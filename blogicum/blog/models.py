from django.contrib.auth import get_user_model
from django.contrib import admin
from django.db import models
from django.urls import reverse
from django.utils.html import mark_safe

from blog.constants import LENGTH_OF_FIELD, MAX_STR_LENGTH

User = get_user_model()


class PublishCreatedModel(models.Model):
    is_published = models.BooleanField(
        "Опубликовано",
        default=True,
        help_text="Снимите галочку, чтобы скрыть публикацию.",
    )
    created_at = models.DateTimeField("Добавлено", auto_now_add=True)

    class Meta:
        abstract = True


class Category(PublishCreatedModel):
    title = models.CharField("Заголовок", max_length=LENGTH_OF_FIELD)
    description = models.TextField("Описание")
    slug = models.SlugField(
        "Идентификатор",
        unique=True,
        help_text=(
            "Идентификатор страницы для URL;"
            " разрешены символы латиницы, цифры, дефис и подчёркивание."
        ),
    )

    class Meta(PublishCreatedModel.Meta):
        verbose_name = "категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.title


class Location(PublishCreatedModel):
    name = models.CharField("Название места", max_length=LENGTH_OF_FIELD)

    class Meta(PublishCreatedModel.Meta):
        verbose_name = "местоположение"
        verbose_name_plural = "Местоположения"

    def __str__(self):
        return self.name


class Post(PublishCreatedModel):
    title = models.CharField("Заголовок", max_length=LENGTH_OF_FIELD)
    text = models.TextField("Текст")
    pub_date = models.DateTimeField(
        "Дата и время публикации",
        help_text=(
            "Если установить дату и время в будущем — "
            "можно делать отложенные публикации."
        ),
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Автор публикации",
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Местоположение",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Категория",
    )

    image = models.ImageField(
        "Изображение",
        upload_to="post_images/",
        blank=True,
    )

    class Meta:
        verbose_name = "публикация"
        verbose_name_plural = "Публикации"
        ordering = ["-pub_date"]
        default_related_name = "posts"

    def __str__(self):
        return self.title[:MAX_STR_LENGTH]

    def get_absolute_url(self):
        return reverse("post_detail", kwargs={"post_id": self.id})

    @admin.display(description="Image")
    def image_tag(self):
        if self.image:
            return mark_safe(
                '<img src="%s" width="50" height="50" />' % (self.image.url)
            )
        return "Нет фото"


class Comment(models.Model):
    text = models.TextField("Текст")
    created_at = models.DateTimeField(auto_now_add=True)

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Автор комментария",
        related_name="users_comments",
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        verbose_name="Публикация",
        related_name="comments",
    )

    class Meta:
        verbose_name = "Комментарий"
        ordering = ["created_at"]
        verbose_name_plural = "Комментарии"

    def __str__(self):
        return (f"Комментарий: {self.id}."
                f"Автор: {self.author}. Пост: {self.post}")
