from __future__ import annotations

import json

from scriptkiddie_core.models import Finding


def to_json(findings: list[Finding], job_meta: dict[str, object] | None = None) -> str:
    output = {
        "metadata": job_meta or {},
        "total_findings": len(findings),
        "findings": [f.model_dump() for f in findings],
        "summary": _summarize(findings),
    }
    return json.dumps(output, indent=2)


def _summarize(findings: list[Finding]) -> dict[str, dict[str, int]]:
    by_severity: dict[str, int] = {}
    by_category: dict[str, int] = {}
    by_rule: dict[str, int] = {}
    for f in findings:
        by_severity[f.severity] = by_severity.get(f.severity, 0) + 1
        by_category[f.category] = by_category.get(f.category, 0) + 1
        by_rule[f.rule_id] = by_rule.get(f.rule_id, 0) + 1
    return {
        "by_severity": by_severity,
        "by_category": by_category,
        "by_rule": by_rule,
    }
