"""Validate structured output schemas and returned JSON values."""

import json
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError

_PRIMITIVES = {"string", "number", "integer", "boolean", "null"}


class InvalidStructuredOutput(ValueError):
    """The output does not match the schema or cannot be encoded as JSON."""


def _validate_nullable_union(
    schema: dict[str, Any], keys: set[str], depth: int, max_depth: int
) -> int:
    choices = schema["anyOf"]
    if (
        keys != {"anyOf"}
        or not isinstance(choices, list)
        or len(choices) < 2
        or not any(
            isinstance(choice, dict) and choice.get("type") == "null"
            for choice in choices
        )
    ):
        raise ValueError("Schemas only support nullable anyOf unions")
    return sum(
        _validate_and_count_properties(choice, depth + 1, max_depth)
        for choice in choices
    )


def _validate_object(schema: dict[str, Any], depth: int, max_depth: int) -> int:
    properties = schema["properties"]
    required = schema["required"]
    if (
        schema["additionalProperties"] is False
        and isinstance(properties, dict)
        and isinstance(required, list)
        and all(isinstance(name, str) for name in required)
        and set(required) == properties.keys()
    ):
        return len(properties) + sum(
            _validate_and_count_properties(child, depth + 1, max_depth)
            for child in properties.values()
        )
    raise ValueError("Unsupported schema keyword or shape")


def _validate_and_count_properties(schema: object, depth: int, max_depth: int) -> int:
    if depth > max_depth or not isinstance(schema, dict):
        raise ValueError(f"Invalid schema node or schema depth exceeds {max_depth}")
    keys = schema.keys() - {"description"}
    if "anyOf" in keys:
        return _validate_nullable_union(schema, keys, depth, max_depth)

    kind = schema.get("type")
    if kind == "object" and keys == {
        "type",
        "properties",
        "required",
        "additionalProperties",
    }:
        return _validate_object(schema, depth, max_depth)
    elif kind == "array" and keys == {"type", "items"}:
        return _validate_and_count_properties(schema["items"], depth + 1, max_depth)
    elif isinstance(kind, str) and kind in _PRIMITIVES:
        if keys == {"type"}:
            return 0
        if kind == "string" and keys == {"type", "enum"}:
            enum = schema["enum"]
            if (
                isinstance(enum, list)
                and enum
                and all(isinstance(item, str) for item in enum)
            ):
                return 0
    raise ValueError("Unsupported schema keyword or shape")


def validate_openai_output_schema(
    schema: dict[str, Any], *, max_bytes: int, max_depth: int, max_properties: int
) -> None:
    """Validate a closed-object schema using the application's supported subset."""
    try:
        size = len(
            json.dumps(
                schema, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).encode()
        )
    except (TypeError, ValueError, RecursionError):
        raise ValueError("Schema must be JSON serializable") from None
    if size > max_bytes:
        raise ValueError(f"Schema exceeds {max_bytes} bytes")
    if schema.get("type") != "object":
        raise ValueError("Schema root must be a closed object")
    if _validate_and_count_properties(schema, 1, max_depth) > max_properties:
        raise ValueError(f"Schema exceeds {max_properties} properties")
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError:
        raise ValueError("Invalid JSON Schema") from None


def validate_structured_output(schema: dict[str, Any], output: object) -> None:
    """Check output against a validated schema and require UTF-8 JSON encoding."""
    try:
        Draft202012Validator(schema).validate(output)
        json.dumps(output, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValidationError, TypeError, ValueError) as exc:
        raise InvalidStructuredOutput("Invalid structured output") from exc
