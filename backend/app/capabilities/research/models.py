"""Research request/response models and validation for the accepted schema subset."""

from typing import Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.structured_output import validate_openai_output_schema


class ResearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    instructions: str = Field(max_length=8_000, min_length=1, pattern=r"\S")
    input: str = Field(max_length=16_000, min_length=1, pattern=r"\S")
    output_schema: dict[str, Any]

    @model_validator(mode="after")
    def validate_output_schema(self) -> Self:
        validate_openai_output_schema(
            self.output_schema, max_bytes=16 * 1024, max_depth=12, max_properties=128
        )
        return self


class ResearchSource(BaseModel):
    url: str


class ResearchResponse(BaseModel):
    output: dict[str, Any]
    sources: list[ResearchSource]


class ResearchError(BaseModel):
    kind: Literal[
        "research_unavailable",
        "research_failed",
        "research_timeout",
    ]
    detail: str
