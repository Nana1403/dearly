import hashlib
from django.conf import settings
from openai import OpenAI

from .prompts import CURATED_PROMPTS, MOOD_OPENERS
from .schemas import PromptRequest, PromptResponse


SYSTEM_PROMPT = """You are Dearly's gentle journaling companion. Create one open-ended, non-clinical writing prompt. Never diagnose, treat, or claim to replace professional mental-health support. Keep the tone warm and avoid assumptions. Return the requested structured fields."""


def _curated(request: PromptRequest) -> PromptResponse:
    options = CURATED_PROMPTS[request.category.value]
    seed = hashlib.sha256(f"{request.mood}:{request.category}:{request.journal_topic}".encode()).digest()[0]
    prompt = MOOD_OPENERS.get(request.mood, "") + options[seed % len(options)]
    return PromptResponse(
        prompt=prompt,
        follow_up_questions=["What detail do you want to remember?", "What did this reveal about what matters to you?"],
        suggested_title="A note to remember",
    )


def generate_prompt(data: PromptRequest) -> tuple[PromptResponse, bool]:
    if not settings.OPENAI_API_KEY:
        return _curated(data), False
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.responses.parse(
            model=settings.OPENAI_MODEL,
            instructions=SYSTEM_PROMPT,
            input=f"Mood: {data.mood or 'not selected'}\nCategory: {data.category.value}\nOptional topic: {data.journal_topic or 'none'}",
            text_format=PromptResponse,
        )
        if response.output_parsed:
            return response.output_parsed, True
    except Exception:
        pass
    return _curated(data), False
