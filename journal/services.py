from datetime import timedelta
from django.utils import timezone


def writing_streak(entries):
    dates = set(entries.filter(is_draft=False).values_list("entry_date", flat=True))
    if not dates:
        return 0
    day = timezone.localdate()
    if day not in dates and day - timedelta(days=1) in dates:
        day -= timedelta(days=1)
    streak = 0
    while day in dates:
        streak += 1
        day -= timedelta(days=1)
    return streak
