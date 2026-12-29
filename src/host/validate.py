import json
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMAS = Path("schemas/mcp")


def errors_of(name, data):
    schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))
    return [e.message for e in Draft202012Validator(schema).iter_errors(data)]
