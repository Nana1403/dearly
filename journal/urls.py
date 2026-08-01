from django.urls import path
from . import views

app_name = "journal"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("entries/", views.entry_list, name="entry_list"),
    path("entries/new/", views.entry_create, name="entry_create"),
    path("entries/<int:pk>/", views.entry_detail, name="entry_detail"),
    path("entries/<int:pk>/edit/", views.entry_edit, name="entry_edit"),
    path("entries/<int:pk>/delete/", views.entry_delete, name="entry_delete"),
    path("entries/<int:pk>/favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("calendar/", views.calendar_view, name="calendar"),
    path("moods/", views.mood_history, name="mood_history"),
    path("prompt/", views.prompt_api, name="prompt_api"),
]
