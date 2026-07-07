from __future__ import annotations

import hashlib
import re
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Any

from .models import Document, Evidence, Finding, PermitPacket, Policy, ReviewResult, Rule

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b")
PHONE_RE = re.compile(r"\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b")


class PermitHarness:
    def __init__(self, policy: Policy, *, redact: bool = True) -> None:
        self.policy = policy
        self.redact = redact

    def review(self, packet: PermitPacket) -> ReviewResult:
        self._validate_scope(packet)
        findings = tuple(self._evaluate_rule(rule, packet.documents) for rule in self.policy.rules)
        triggered_gates = tuple(self._triggered_gates(findings))
        prompt_bundle = tuple(self._build_prompt(rule, finding, packet) for rule, finding in zip(self.policy.rules, findings))
        return ReviewResult(
            packet_name=packet.project_name,
            jurisdiction=packet.jurisdiction,
            permit_type=packet.permit_type,
            findings=findings,
            triggered_gates=triggered_gates,
            prompt_bundle=prompt_bundle,
            audit=self._audit(packet, findings, triggered_gates),
        )

    def _validate_scope(self, packet: PermitPacket) -> None:
        if packet.permit_type != self.policy.permit_type:
            raise ValueError(
                f"packet permit_type {packet.permit_type!r} does not match policy {self.policy.permit_type!r}"
            )

    def _evaluate_rule(self, rule: Rule, documents: tuple[Document, ...]) -> Finding:
        evidence = tuple(self._find_evidence(rule, documents))
        if len(evidence) >= rule.minimum_evidence:
            status = "ready_for_model_review"
            rationale = f"Found {len(evidence)} evidence snippet(s) matching policy terms."
            next_action = "Send the evidence pack to an LLM reviewer or a human plan reviewer."
        else:
            status = "missing_evidence"
            rationale = f"Expected at least {rule.minimum_evidence} evidence snippet(s), found {len(evidence)}."
            next_action = "Request the missing document detail before model review."

        return Finding(
            rule_id=rule.id,
            title=rule.title,
            severity=rule.severity,
            status=status,
            rationale=rationale,
            evidence=evidence,
            next_action=next_action,
        )

    def _find_evidence(self, rule: Rule, documents: tuple[Document, ...]) -> list[Evidence]:
        evidence: list[Evidence] = []
        for document in documents:
            haystack = document.text.lower()
            matched_terms = tuple(term for term in rule.required_terms if term.lower() in haystack)
            if not matched_terms:
                continue
            evidence.append(
                Evidence(
                    document_id=document.id,
                    document_title=document.title,
                    snippet=self._snippet(document.text, matched_terms[0]),
                    matched_terms=matched_terms,
                )
            )
        return evidence

    def _snippet(self, text: str, term: str, radius: int = 180) -> str:
        index = text.lower().find(term.lower())
        if index < 0:
            snippet = text[: radius * 2]
        else:
            start = max(index - radius, 0)
            end = min(index + len(term) + radius, len(text))
            snippet = text[start:end]
        return self._redact(" ".join(snippet.split()))

    def _redact(self, text: str) -> str:
        if not self.redact:
            return text
        text = EMAIL_RE.sub("[redacted-email]", text)
        return PHONE_RE.sub("[redacted-phone]", text)

    def _build_prompt(self, rule: Rule, finding: Finding, packet: PermitPacket) -> dict[str, Any]:
        evidence = [asdict(item) for item in finding.evidence]
        return {
            "task": "municipal_permit_policy_review",
            "packet": {
                "project_name": packet.project_name,
                "jurisdiction": packet.jurisdiction,
                "permit_type": packet.permit_type,
            },
            "rule": {
                "id": rule.id,
                "title": rule.title,
                "severity": rule.severity,
                "instructions": rule.review_prompt,
            },
            "evidence": evidence,
            "output_schema": {
                "decision": "pass | fail | needs_human_review",
                "citations": ["document_id:snippet"],
                "reviewer_notes": "string",
                "confidence": "low | medium | high",
            },
        }

    def _triggered_gates(self, findings: tuple[Finding, ...]) -> list[dict[str, str]]:
        triggered: list[dict[str, str]] = []
        for gate in self.policy.human_gates:
            criteria = _parse_gate(gate.when)
            for finding in findings:
                if all(getattr(finding, key, None) == value for key, value in criteria.items()):
                    triggered.append(
                        {
                            "gate_id": gate.id,
                            "rule_id": finding.rule_id,
                            "reason": gate.reason,
                        }
                    )
        return triggered

    def _audit(
        self,
        packet: PermitPacket,
        findings: tuple[Finding, ...],
        triggered_gates: tuple[dict[str, str], ...],
    ) -> dict[str, Any]:
        document_hashes = {
            document.id: hashlib.sha256(document.text.encode("utf-8")).hexdigest()
            for document in packet.documents
        }
        return {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "policy_jurisdiction": self.policy.jurisdiction,
            "policy_permit_type": self.policy.permit_type,
            "documents": document_hashes,
            "finding_count": len(findings),
            "triggered_gate_count": len(triggered_gates),
        }


def _parse_gate(expression: str) -> dict[str, str]:
    criteria: dict[str, str] = {}
    for part in expression.split():
        if ":" not in part:
            continue
        key, value = part.split(":", 1)
        criteria[key] = value
    return criteria

