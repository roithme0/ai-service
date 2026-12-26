import json

import pytest

from app.core.structured_output import validate_openai_output_schema


def _object(properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


def _validate(schema, *, max_bytes=1024, max_depth=4, max_properties=3):
    validate_openai_output_schema(
        schema,
        max_bytes=max_bytes,
        max_depth=max_depth,
        max_properties=max_properties,
    )


def test_accepts_closed_objects_with_nullable_values():
    _validate(_object({"name": {"anyOf": [{"type": "string"}, {"type": "null"}]}}))


def test_limits_are_configurable():
    schema = _object({"nested": _object({"value": {"type": "string"}})})
    size = len(json.dumps(schema, ensure_ascii=False, separators=(",", ":")).encode())
    _validate(schema, max_bytes=size, max_depth=3, max_properties=2)

    with pytest.raises(ValueError, match="bytes"):
        _validate(schema, max_bytes=size - 1)
    with pytest.raises(ValueError, match="depth"):
        _validate(schema, max_depth=2)
    with pytest.raises(ValueError, match="properties"):
        _validate(schema, max_properties=1)


@pytest.mark.parametrize(
    "schema",
    [
        {"type": "string"},
        _object({"value": {"$ref": "https://example.org/schema"}}),
        {**_object({"value": {"type": "string"}}), "additionalProperties": True},
        _object({"value": {"anyOf": [{"type": "string"}, {"type": "number"}]}}),
        _object({"value": {"type": "string", "description": 42}}),
    ],
)
def test_rejects_unsupported_or_invalid_schemas(schema):
    with pytest.raises(ValueError):
        _validate(schema)
