from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("journal/", include("journal.urls")),
    path("", TemplateView.as_view(template_name="landing.html"), name="landing"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
