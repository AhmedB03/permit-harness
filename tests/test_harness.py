import unittest

from permit_harness import PermitHarness
from permit_harness.models import Document, HumanGate, PermitPacket, Policy, Rule


class PermitHarnessTest(unittest.TestCase):
    def test_review_builds_findings_and_redacts_evidence(self):
        policy = Policy(
            jurisdiction="Example City",
            permit_type="residential-small-project",
            rules=(
                Rule(
                    id="site-plan-setbacks",
                    title="Site plan includes setbacks",
                    severity="high",
                    required_terms=("site plan", "setback"),
                    review_prompt="Check setbacks.",
                ),
            ),
        )
        packet = PermitPacket(
            project_name="ADU",
            jurisdiction="Example City",
            permit_type="residential-small-project",
            applicant="Applicant",
            documents=(
                Document(
                    id="A1",
                    title="Site Plan",
                    text="Site plan lists a 7 ft side setback. Call 312-555-0100.",
                ),
            ),
        )

        result = PermitHarness(policy).review(packet)

        self.assertEqual(result.findings[0].status, "ready_for_model_review")
        self.assertEqual(result.findings[0].evidence_count, 1)
        self.assertIn("[redacted-phone]", result.findings[0].evidence[0].snippet)
        self.assertEqual(result.prompt_bundle[0]["rule"]["id"], "site-plan-setbacks")

    def test_missing_high_risk_evidence_triggers_human_gate(self):
        policy = Policy(
            jurisdiction="Example City",
            permit_type="residential-small-project",
            rules=(
                Rule(
                    id="egress",
                    title="Bedroom egress",
                    severity="high",
                    required_terms=("egress",),
                    review_prompt="Check egress.",
                ),
            ),
            human_gates=(
                HumanGate(
                    id="high-risk-missing-evidence",
                    when="severity:high status:missing_evidence",
                    reason="Human review required.",
                ),
            ),
        )
        packet = PermitPacket(
            project_name="ADU",
            jurisdiction="Example City",
            permit_type="residential-small-project",
            applicant="Applicant",
            documents=(Document(id="A1", title="Floor Plan", text="Bedroom plan."),),
        )

        result = PermitHarness(policy).review(packet)

        self.assertEqual(result.findings[0].status, "missing_evidence")
        self.assertEqual(result.triggered_gates[0]["gate_id"], "high-risk-missing-evidence")

    def test_policy_and_packet_type_must_match(self):
        policy = Policy(jurisdiction="Example City", permit_type="commercial", rules=())
        packet = PermitPacket(
            project_name="ADU",
            jurisdiction="Example City",
            permit_type="residential",
            applicant="Applicant",
            documents=(),
        )

        with self.assertRaises(ValueError):
            PermitHarness(policy).review(packet)


if __name__ == "__main__":
    unittest.main()

