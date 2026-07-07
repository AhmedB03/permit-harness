from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Document, HumanGate, PermitPacket, Policy, Rule


def load_packet(path: str | Path) -> PermitPacket:
    data = _load_json(path)
    documents = tuple(
        Document(
            id=str(item["id"]),
            title=str(item["title"]),
            text=str(item.get("text", "")),
            tags=tuple(str(tag) for tag in item.get("tags", ())),
        )
        for item in data.get("documents", ())
    )
    return PermitPacket(
        project_name=str(data["project_name"]),
        jurisdiction=str(data["jurisdiction"]),
        permit_type=str(data["permit_type"]),
        applicant=str(data.get("applicant", "")),
        documents=documents,
        metadata=dict(data.get("metadata", {})),
    )


def load_policy(path: str | Path) -> Policy:
    data = _load_json(path)
    rules = tuple(
        Rule(
            id=str(item["id"]),
            title=str(item["title"]),
            severity=str(item.get("severity", "medium")),
            required_terms=tuple(str(term) for term in item.get("required_terms", ())),
            review_prompt=str(item.get("review_prompt", "")),
            minimum_evidence=int(item.get("minimum_evidence", 1)),
        )
        for item in data.get("rules", ())
    )
    gates = tuple(
        HumanGate(
            id=str(item["id"]),
            when=str(item["when"]),
            reason=str(item["reason"]),
        )
        for item in data.get("human_gates", ())
    )
    return Policy(
        jurisdiction=str(data["jurisdiction"]),
        permit_type=str(data["permit_type"]),
        rules=rules,
        human_gates=gates,
    )


def _load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        loaded = json.load(handle)
    if not isinstance(loaded, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return loaded

