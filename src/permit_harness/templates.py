POLICY_TEMPLATE = {
    "jurisdiction": "Example City",
    "permit_type": "residential-small-project",
    "rules": [
        {
            "id": "site-plan-setbacks",
            "title": "Site plan includes setback dimensions",
            "severity": "high",
            "required_terms": ["site plan", "setback"],
            "minimum_evidence": 1,
            "review_prompt": "Confirm that front, side, and rear setbacks are identified and cite the source.",
        }
    ],
    "human_gates": [
        {
            "id": "high-risk-missing-evidence",
            "when": "severity:high status:missing_evidence",
            "reason": "A human reviewer must inspect missing high-risk evidence.",
        }
    ],
}

PACKET_TEMPLATE = {
    "project_name": "Detached garage conversion",
    "jurisdiction": "Example City",
    "permit_type": "residential-small-project",
    "applicant": "Example Applicant",
    "documents": [
        {
            "id": "site-plan",
            "title": "Site Plan",
            "tags": ["drawing"],
            "text": "Site plan shows a 20 ft rear setback and 8 ft side setback.",
        }
    ],
}

