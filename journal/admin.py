from django.contrib import admin
from .models import JournalEntry, Tag, WritingPrompt


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "entry_date", "mood", "is_draft", "is_locked")
    list_filter = ("mood", "category", "is_draft", "is_locked")
    search_fields = ("title", "content", "user__username")

admin.site.register(Tag)
admin.site.register(WritingPrompt)
