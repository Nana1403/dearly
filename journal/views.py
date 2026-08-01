import calendar as calendar_module
import json
from collections import Counter
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ai_assistant.schemas import PromptRequest
from ai_assistant.services import generate_prompt
from .forms import JournalEntryForm, UnlockEntryForm
from .models import JournalEntry, WritingPrompt
from .services import writing_streak


def _entry(request, pk):
    return get_object_or_404(JournalEntry.objects.prefetch_related("tags"), pk=pk, user=request.user)


def _can_open(request, entry):
    return not entry.is_locked or request.session.get(f"unlocked_entry_{entry.pk}", False)


@login_required
def dashboard(request):
    entries = request.user.journal_entries.all()
    published = entries.filter(is_draft=False)
    week_start = timezone.localdate() - timedelta(days=6)
    moods = [m for m in published.exclude(mood="").values_list("mood", flat=True)]
    most_common = Counter(moods).most_common(1)
    prompt, _ = generate_prompt(PromptRequest(category="self-reflection"))
    context = {
        "recent_entries": entries[:4],
        "favorites": entries.filter(is_favorite=True)[:3],
        "total_entries": entries.count(),
        "week_entries": published.filter(entry_date__gte=week_start).count(),
        "streak": writing_streak(entries),
        "most_common_mood": most_common[0][0] if most_common else "Not enough pages yet",
        "daily_prompt": prompt.prompt,
        "moods": JournalEntry.MOODS,
    }
    return render(request, "journal/dashboard.html", context)


@login_required
def entry_list(request):
    entries = request.user.journal_entries.prefetch_related("tags")
    query = request.GET.get("q", "").strip()
    mood = request.GET.get("mood", "")
    category = request.GET.get("category", "")
    status = request.GET.get("status", "")
    if query:
        entries = entries.filter(Q(title__icontains=query) | Q(content__icontains=query) | Q(tags__name__icontains=query)).distinct()
    if mood:
        entries = entries.filter(mood=mood)
    if category:
        entries = entries.filter(category=category)
    if status == "favorites":
        entries = entries.filter(is_favorite=True)
    elif status == "drafts":
        entries = entries.filter(is_draft=True)
    return render(request, "journal/entry_list.html", {"entries": entries, "moods": JournalEntry.MOOD_CHOICES, "categories": JournalEntry.CATEGORIES})


@login_required
def entry_create(request):
    initial = {}
    if request.method == "GET":
        initial = {"prompt_used": request.GET.get("prompt", "")[:500], "mood": request.GET.get("mood", "")}
    form = JournalEntryForm(request.POST or None, request.FILES or None, user=request.user, initial=initial)
    if request.method == "POST" and form.is_valid():
        entry = form.save()
        messages.success(request, "Draft tucked away." if entry.is_draft else "Your page is safely saved.")
        return redirect(entry)
    return render(request, "journal/entry_form.html", {"form": form, "editing": False})


@login_required
def entry_detail(request, pk):
    entry = _entry(request, pk)
    if entry.is_locked and not _can_open(request, entry):
        form = UnlockEntryForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            secret = form.cleaned_data["secret"]
            if request.user.check_password(secret) or request.user.profile.check_journal_pin(secret):
                request.session[f"unlocked_entry_{entry.pk}"] = True
                return redirect(entry)
            form.add_error("secret", "That password or PIN did not match.")
        return render(request, "journal/entry_locked.html", {"entry": entry, "form": form})
    return render(request, "journal/entry_detail.html", {"entry": entry})


@login_required
def entry_edit(request, pk):
    entry = _entry(request, pk)
    if not _can_open(request, entry):
        messages.info(request, "Unlock this page before editing it.")
        return redirect(entry)
    form = JournalEntryForm(request.POST or None, request.FILES or None, instance=entry, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your changes are saved.")
        return redirect(entry)
    return render(request, "journal/entry_form.html", {"form": form, "entry": entry, "editing": True})


@login_required
@require_POST
def entry_delete(request, pk):
    entry = _entry(request, pk)
    if not _can_open(request, entry):
        messages.error(request, "Unlock this page before deleting it.")
        return redirect(entry)
    entry.delete()
    messages.success(request, "The page was removed.")
    return redirect("journal:entry_list")


@login_required
@require_POST
def toggle_favorite(request, pk):
    entry = _entry(request, pk)
    entry.is_favorite = not entry.is_favorite
    entry.save(update_fields=["is_favorite"])
    return redirect(request.POST.get("next") or entry)


@login_required
def calendar_view(request):
    today = timezone.localdate()
    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))
        current = date(year, month, 1)
    except (TypeError, ValueError):
        current = today.replace(day=1)
    if current.month == 1:
        previous = date(current.year - 1, 12, 1)
    else:
        previous = date(current.year, current.month - 1, 1)
    if current.month == 12:
        following = date(current.year + 1, 1, 1)
    else:
        following = date(current.year, current.month + 1, 1)
    month_entries = request.user.journal_entries.filter(entry_date__year=current.year, entry_date__month=current.month)
    entries_by_day = {}
    for entry in month_entries:
        entries_by_day.setdefault(entry.entry_date.day, []).append(entry)
    weeks = []
    for week in calendar_module.Calendar(firstweekday=6).monthdayscalendar(current.year, current.month):
        weeks.append([{"number": day, "entries": entries_by_day.get(day, [])} if day else None for day in week])
    return render(request, "journal/calendar.html", {"current": current, "previous": previous, "following": following, "weeks": weeks})


@login_required
def mood_history(request):
    entries = request.user.journal_entries.exclude(mood="").order_by("-entry_date")[:60]
    counts = Counter(entries.values_list("mood", flat=True))
    mood_rows = [{"key": key, "label": label, "icon": icon, "count": counts.get(key, 0)} for key, label, icon in JournalEntry.MOODS]
    return render(request, "journal/mood_history.html", {"entries": entries, "mood_rows": mood_rows})


@login_required
@require_POST
def prompt_api(request):
    try:
        payload = json.loads(request.body or "{}")
        data = PromptRequest.model_validate(payload)
        prompt, used_ai = generate_prompt(data)
        WritingPrompt.objects.create(prompt_text=prompt.prompt, category=data.category.value, mood=data.mood, is_ai_generated=used_ai)
        return JsonResponse({**prompt.model_dump(), "is_ai_generated": used_ai})
    except (ValueError, TypeError) as exc:
        return JsonResponse({"error": "Please choose a valid prompt category."}, status=400)
