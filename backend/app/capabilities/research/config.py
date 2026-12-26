"""Configuration for the stateless research capability."""

from functools import lru_cache

from pydantic import field_validator

from app.core.config import ProviderSettings

MAX_MODEL_REQUESTS = 2
MAX_HOSTED_CALLS_PER_RESPONSE = 4
MAX_SOURCES = 100


class ResearchSettings(ProviderSettings):
    research_openai_model: str | None = None

    @field_validator("research_openai_model", mode="before")
    @classmethod
    def empty_value_is_unset(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip() or None
        return value


@lru_cache(maxsize=1)
def get_research_settings() -> ResearchSettings:
    return ResearchSettings()
