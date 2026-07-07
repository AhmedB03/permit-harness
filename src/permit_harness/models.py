from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    text: str
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class PermitPacket:
    project_name: str
    jurisdiction: str
    permit_type: str
    applicant: str
    documents: tuple[Document, ...]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    severity: str
    required_terms: tuple[str, ...]
    review_prompt: str
    minimum_evidence: int = 1


@dataclass(frozen=True)
class HumanGate:
    id: str
    when: str
    reason: str


@dataclass(frozen=True)
class Policy:
    jurisdiction: str
    permit_type: str
    rules: tuple[Rule, ...]
    human_gates: tuple[HumanGate, ...] = ()


@dataclass(frozen=True)
class Evidence:
    document_id: str
    document_title: str
    snippet: str
    matched_terms: tuple[str, ...]


@dataclass(frozen=True)
class Finding:
    rule_id: str
    title: str
    severity: str
    status: str
    rationale: str
    evidence: tuple[Evidence, ...]
    next_action: str

    @property
    def evidence_count(self) -> int:
        return len(self.evidence)


@dataclass(frozen=True)
class ReviewResult:
    packet_name: str
    jurisdiction: str
    permit_type: str
    findings: tuple[Finding, ...]
    triggered_gates: tuple[dict[str, str], ...]
    prompt_bundle: tuple[dict[str, Any], ...]
    audit: dict[str, Any]

