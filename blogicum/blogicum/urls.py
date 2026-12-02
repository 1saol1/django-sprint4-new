from django.contrib import admin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.urls import include, path, reverse_lazy
from django.views.generic import CreateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("pages/", include("pages.urls")),
    path("", include("blog.urls")),
    path(
        "auth/registration/",
        CreateView.as_view(
            template_name="registration/registration_form.html",
            form_class=UserCreationForm,
            model=User,
            success_url=reverse_lazy("index"),
        ),
        name="registration",
    ),
    path("auth/", include("django.contrib.auth.urls")),
]


handler404 = "pages.views.page_not_found"
handler403 = "pages.views.permission_denied"
handler500 = "pages.views.server_error"
