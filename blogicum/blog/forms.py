from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from core.constants import MODERATION_ERROR

from .models import Category, Comment, Post
from .moderation import is_toxic

User = get_user_model()


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        exclude = ['author']
        widgets = {
            "pub_date": forms.DateTimeInput(format='%Y-%m-%d %H:%M',
                                            attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["category"].queryset = (
            Category.objects.filter(is_published=True)
        )
        self.fields["category"].required = False


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "username", "email"]


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {
            'text': forms.Textarea(
                attrs={
                    'rows': 4,
                    'cols': 40,
                }
            )
        }

    def clean_text(self):
        text = self.cleaned_data.get("text")
        if text and is_toxic(text):
            raise ValidationError(MODERATION_ERROR)

        return text
