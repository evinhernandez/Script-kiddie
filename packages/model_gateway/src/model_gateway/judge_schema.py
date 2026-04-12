from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

type Decision = Literal["allow", "block", "manual_review"]


class JudgeVerdict(BaseModel):
    decision: Decision = "manual_review"
    confidence: float = 0.5
    confirmed_findings: list[str] = Field(default_factory=list)
    false_positives: list[str] = Field(default_factory=list)
    notes: str = ""


def extract_first_json_object(text: str) -> str | None:
    """Use raw_decode so braces inside string values don't confuse the parser."""
    import json
    start = text.find("{")
    if start == -1:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(text, start)
        return json.dumps(obj)
    except json.JSONDecodeError:
        return None
