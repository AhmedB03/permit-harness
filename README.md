# permit-harness

`permit-harness` is a small Python library and CLI for building auditable LLM agent workflows around municipal permit packets.

Municipal permitting is document-heavy, slow to modernize, and risky to automate blindly. This project focuses on the boring but necessary middle layer: convert a permit packet and local policy checklist into deterministic evidence packs, missing-evidence findings, and LLM-ready review prompts that a human plan reviewer can audit.

It does **not** call an LLM. Bring OpenAI, Anthropic, local models, or no model at all.

## Why this exists

Most agent demos skip the parts public-sector teams actually need:

- traceable evidence snippets
- deterministic preflight checks before model calls
- human review gates for high-risk findings
- jurisdiction-specific policy files
- redacted prompts that can be saved in an audit log

`permit-harness` gives you those primitives in a tiny package.

## Install

```powershell
python -m pip install -e .
```

No runtime dependencies are required.

## Quick Start

Run the sample accessory dwelling unit packet against a small residential policy:

```powershell
python -m permit_harness.cli review examples\accessory-dwelling-unit.packet.json examples\small-residential.policy.json
```

JSON output:

```powershell
python -m permit_harness.cli review examples\accessory-dwelling-unit.packet.json examples\small-residential.policy.json --format json
```

Create starter files:

```powershell
python -m permit_harness.cli template policy > my-city.policy.json
python -m permit_harness.cli template packet > garage-conversion.packet.json
```

## Python API

```python
from permit_harness import PermitHarness, load_packet, load_policy

packet = load_packet("examples/accessory-dwelling-unit.packet.json")
policy = load_policy("examples/small-residential.policy.json")

result = PermitHarness(policy).review(packet)

for finding in result.findings:
    print(finding.rule_id, finding.status, finding.evidence_count)
```

## Policy Shape

Policies are plain JSON so they can live next to a city, county, or consultant workflow.

```json
{
  "jurisdiction": "Example City",
  "permit_type": "residential-small-project",
  "rules": [
    {
      "id": "site-plan-setbacks",
      "title": "Site plan includes setbacks",
      "severity": "high",
      "required_terms": ["site plan", "setback"],
      "review_prompt": "Confirm that front, side, and rear setbacks are identified."
    }
  ],
  "human_gates": [
    {
      "id": "high-risk-missing-evidence",
      "when": "severity:high status:missing_evidence",
      "reason": "A reviewer must inspect missing high-risk evidence."
    }
  ]
}
```

## What You Can Build On Top

- adapters for Laserfiche, Accela, EnerGov, SharePoint, or S3 packet storage
- OpenAI/Anthropic/local model runners that consume `prompt_bundle`
- jurisdiction policy packs
- reviewer dashboards
- redline comments back into PDFs
- evaluation datasets for plan-check agents

## Development

```powershell
$env:PYTHONPATH="src"; python -m unittest discover -s tests
```

## Status

Alpha. The project intentionally starts with deterministic packet triage and prompt generation before adding provider-specific LLM integrations.
