from enum import Enum
from pydantic import BaseModel, Field


class PromptCategory(str, Enum):
    SELF_REFLECTION = "self-reflection"
    GRATITUDE = "gratitude"
    GOALS = "goals"
    RELATIONSHIPS = "relationships"
    SCHOOL_WORK = "school-work"
    CREATIVITY = "creativity"
    STRESS_RELIEF = "stress-relief"
    PERSONAL_GROWTH = "personal-growth"


class PromptRequest(BaseModel):
    mood: str = Field(default="", max_length=20)
    category: PromptCategory = PromptCategory.SELF_REFLECTION
    journal_topic: str = Field(default="", max_length=200)


class PromptResponse(BaseModel):
    prompt: str = Field(min_length=8, max_length=500)
    follow_up_questions: list[str] = Field(min_length=1, max_length=3)
    suggested_title: str = Field(min_length=1, max_length=120)
