from django.conf import settings
from django.db import models
from django.urls import reverse


class Tag(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="journal_tags")
    name = models.CharField(max_length=40)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "name"], name="unique_tag_per_user")]
        ordering = ["name"]

    def __str__(self):
        return f"#{self.name}"


class WritingPrompt(models.Model):
    prompt_text = models.TextField()
    category = models.CharField(max_length=30)
    mood = models.CharField(max_length=20, blank=True)
    is_ai_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.prompt_text[:60]


class JournalEntry(models.Model):
    MOODS = [
        ("happy", "Happy", "😊"), ("calm", "Calm", "😌"), ("excited", "Excited", "🤩"),
        ("sad", "Sad", "😔"), ("angry", "Angry", "😠"), ("stressed", "Stressed", "😣"),
        ("tired", "Tired", "😴"), ("confused", "Confused", "😕"),
    ]
    MOOD_CHOICES = [(key, label) for key, label, icon in MOODS]
    CATEGORIES = [
        ("personal", "Personal"), ("school", "School"), ("work", "Work"),
        ("family", "Family"), ("relationships", "Relationships"), ("dreams", "Dreams"),
        ("goals", "Goals"), ("gratitude", "Gratitude"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="journal_entries")
    title = models.CharField(max_length=180)
    content = models.TextField(blank=True)
    mood = models.CharField(max_length=20, choices=MOOD_CHOICES, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORIES, default="personal")
    prompt_used = models.TextField(blank=True)
    is_draft = models.BooleanField(default=False)
    is_favorite = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    image = models.ImageField(upload_to="journal/%Y/%m/", blank=True, null=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name="entries")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    entry_date = models.DateField()

    class Meta:
        ordering = ["-entry_date", "-created_at"]
        indexes = [models.Index(fields=["user", "entry_date"]), models.Index(fields=["user", "mood"])]

    @property
    def mood_icon(self):
        return next((icon for key, label, icon in self.MOODS if key == self.mood), "✦")

    def get_absolute_url(self):
        return reverse("journal:entry_detail", kwargs={"pk": self.pk})

    def __str__(self):
        return self.title
