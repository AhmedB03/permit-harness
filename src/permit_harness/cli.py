from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from typing import Sequence

from .core import PermitHarness
from .io import load_packet, load_policy
from .templates import PACKET_TEMPLATE, POLICY_TEMPLATE


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="permit-harness")
    subparsers = parser.add_subparsers(dest="command", required=True)

    review = subparsers.add_parser("review", help="Review a permit packet against a policy file.")
    review.add_argument("packet")
    review.add_argument("policy")
    review.add_argument("--format", choices=("text", "json"), default="text")
    review.add_argument("--no-redact", action="store_true", help="Disable email and phone redaction in snippets.")

    template = subparsers.add_parser("template", help="Print a starter JSON template.")
    template.add_argument("kind", choices=("packet", "policy"))

    args = parser.parse_args(argv)
    if args.command == "review":
        packet = load_packet(args.packet)
        policy = load_policy(args.policy)
        result = PermitHarness(policy, redact=not args.no_redact).review(packet)
        if args.format == "json":
            print(json.dumps(asdict(result), indent=2))
        else:
            print(_format_text(result))
        return 0

    if args.command == "template":
        template_data = POLICY_TEMPLATE if args.kind == "policy" else PACKET_TEMPLATE
        print(json.dumps(template_data, indent=2))
        return 0

    return 1


def _format_text(result: object) -> str:
    lines = [
        f"Packet: {result.packet_name}",
        f"Jurisdiction: {result.jurisdiction}",
        f"Permit type: {result.permit_type}",
        "",
        "Findings:",
    ]
    for finding in result.findings:
        lines.extend(
            [
                f"- [{finding.status}] {finding.rule_id}: {finding.title}",
                f"  severity: {finding.severity}",
                f"  evidence: {finding.evidence_count}",
                f"  next: {finding.next_action}",
            ]
        )
    if result.triggered_gates:
        lines.append("")
        lines.append("Human gates:")
        for gate in result.triggered_gates:
            lines.append(f"- {gate['gate_id']} for {gate['rule_id']}: {gate['reason']}")
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())

