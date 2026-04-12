from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

type Severity = Literal["low", "medium", "high", "critical"]


class Rule(BaseModel):
    id: str
    title: str
    category: str = "ai-security"
    severity: Severity = "medium"
    file_globs: list[str] = Field(default_factory=lambda: ["**/*"])
    exclude_globs: list[str] = Field(default_factory=list)
    patterns: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    message: str = ""
    remediation: str = ""
    cwe_ids: list[str] = Field(default_factory=list)
    owasp_ids: list[str] = Field(default_factory=list)


class Finding(BaseModel):
    rule_id: str
    title: str
    category: str
    severity: Severity
    file: str
    line: int
    match: str
    message: str = ""
    remediation: str = ""
    cwe_ids: list[str] = Field(default_factory=list)
    owasp_ids: list[str] = Field(default_factory=list)
    fingerprint: str = ""
