from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

Decision = Literal["allow","block","manual_review"]

class JudgeVerdict(BaseModel):
    decision: Decision = "manual_review"
    confidence: float = 0.5
    confirmed_findings: List[str] = Field(default_factory=list)
    false_positives: List[str] = Field(default_factory=list)
    notes: str = ""

def extract_first_json_object(text: str) -> Optional[str]:
    """Use raw_decode so braces inside string values don't confuse the parser."""
    import json
    start = text.find("{")
    if start == -1:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(text, start)
        # Re-serialize so callers get a consistent string representation
        return json.dumps(obj)
    except json.JSONDecodeError:
        return None
