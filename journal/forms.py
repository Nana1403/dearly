from django import forms
from django.utils import timezone

from .models import JournalEntry, Tag


class JournalEntryForm(forms.ModelForm):
    tags_text = forms.CharField(required=False, label="Tags", help_text="Separate tags with commas", widget=forms.TextInput(attrs={"placeholder": "growth, memories"}))

    class Meta:
        model = JournalEntry
        fields = ("title", "content", "mood", "category", "entry_date", "prompt_used", "is_draft", "is_favorite", "is_locked", "image")
        widgets = {
            "content": forms.Textarea(attrs={"rows": 12, "placeholder": "Dear diary…"}),
            "entry_date": forms.DateInput(attrs={"type": "date"}),
            "prompt_used": forms.HiddenInput(),
            "mood": forms.RadioSelect(),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if not self.is_bound and not self.instance.pk:
            self.initial["entry_date"] = timezone.localdate()
        if self.instance.pk:
            self.initial["tags_text"] = ", ".join(self.instance.tags.values_list("name", flat=True))

    def clean_tags_text(self):
        raw = self.cleaned_data.get("tags_text", "")
        names = []
        for part in raw.split(","):
            name = part.strip().lstrip("#").lower()
            if name and name not in names:
                names.append(name)
        if len(names) > 10:
            raise forms.ValidationError("Please use no more than 10 tags.")
        return names

    def save(self, commit=True):
        entry = super().save(commit=False)
        if self.user:
            entry.user = self.user
        if commit:
            entry.save()
            tags = [Tag.objects.get_or_create(user=self.user, name=name)[0] for name in self.cleaned_data["tags_text"]]
            entry.tags.set(tags)
        return entry


class UnlockEntryForm(forms.Form):
    secret = forms.CharField(widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}), label="Password or journal PIN")
