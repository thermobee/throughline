import unittest

from throughline.checks import run_checks, surfaced_nodes
from throughline.content import load_corpus
from throughline.graph import CycleError, build_sequence, prerequisite_closure, topological_order

from fixtures import SCENARIOS


class TestOrdering(unittest.TestCase):
    def setUp(self):
        self.corpus = load_corpus()

    def test_graph_is_acyclic(self):
        topological_order(self.corpus)

    def test_ordering_is_deterministic(self):
        """Two runs over the same content must produce the same page, or diffs stop
        meaning anything."""
        first = [n.id for n in topological_order(self.corpus)]
        second = [n.id for n in topological_order(self.corpus)]
        self.assertEqual(first, second)

    def test_prerequisites_always_precede_dependents(self):
        order = [n.id for n in topological_order(self.corpus)]
        for node in self.corpus.nodes.values():
            for dep in node.all_prerequisites:
                if dep in order:
                    self.assertLess(
                        order.index(dep), order.index(node.id),
                        f"{dep} must come before {node.id}",
                    )

    def test_cdb_never_precedes_dtc(self):
        """build-doc.md s6: a user told to apply for the CDB without the DTC first
        will fail."""
        order = [n.id for n in topological_order(self.corpus)]
        self.assertLess(order.index("dtc"), order.index("cdb"))

    def test_sequence_pulls_in_unsurfaced_prerequisites(self):
        answers = {"q_dtc_status": "approved", "q_age_band": "18-64", "q_filed_return": "no"}
        steps = build_sequence(self.corpus, ["cdb"], answers)
        ids = [s.node.id for s in steps]
        self.assertIn("dtc", ids)
        self.assertIn("file-tax-return", ids)
        self.assertLess(ids.index("dtc"), ids.index("cdb"))

    def test_blocked_steps_are_marked(self):
        answers = {"q_dtc_status": "never", "q_age_band": "18-64", "q_filed_return": "no"}
        steps = {s.node.id: s for s in build_sequence(self.corpus, ["cdb"], answers)}
        self.assertTrue(steps["cdb"].is_blocked)
        self.assertIn("dtc", steps["cdb"].blocked_by)

    def test_satisfied_prerequisites_are_marked_done(self):
        answers = {"q_dtc_status": "approved", "q_age_band": "18-64", "q_filed_return": "yes"}
        steps = {s.node.id: s for s in build_sequence(self.corpus, ["cdb"], answers)}
        self.assertTrue(steps["dtc"].done)
        self.assertFalse(steps["cdb"].done)

    def test_closure_is_transitive(self):
        self.assertIn("dtc", prerequisite_closure(self.corpus, "dtc-retroactive"))
        self.assertIn("file-tax-return", prerequisite_closure(self.corpus, "dtc-retroactive"))


class TestScenarios(unittest.TestCase):
    """Every scenario is a promise build-doc.md makes about the product."""

    def setUp(self):
        self.corpus = load_corpus()

    def test_scenarios(self):
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario["name"]):
                answers = scenario["answers"]
                fired = {h.check.id for h in run_checks(self.corpus, answers)}
                for expected in scenario["expect_checks"]:
                    self.assertIn(expected, fired)

                nodes = surfaced_nodes(self.corpus, answers)
                sequence = {s.node.id for s in build_sequence(self.corpus, [n.id for n in nodes], answers)}
                for expected in scenario["expect_in_sequence"]:
                    self.assertIn(expected, sequence)
                for unexpected in scenario["expect_not_in_sequence"]:
                    self.assertNotIn(unexpected, sequence)

    def test_empty_answers_surface_nothing(self):
        """An unanswered questionnaire must not fire every check at once."""
        self.assertEqual(run_checks(self.corpus, {}), [])
        self.assertEqual(surfaced_nodes(self.corpus, {}), [])

    def test_tdp_is_suppressed_for_odsp_recipients(self):
        """build-doc.md s5.2: ODB is automatic on ODSP, so TDP is not for them."""
        answers = {"q_ontario": "yes", "q_odsp_status": "receiving", "q_drug_costs": "high"}
        self.assertNotIn("tdp", {n.id for n in surfaced_nodes(self.corpus, answers)})

    def test_no_check_asserts_eligibility(self):
        """build-doc.md s7: it does not tell anyone they qualify."""
        forbidden = ("you qualify", "you are eligible", "they qualify", "they are eligible")
        for check in self.corpus.checks:
            text = (check.say + " " + check.then).lower()
            for phrase in forbidden:
                self.assertNotIn(phrase, text, f"{check.id} asserts eligibility")


if __name__ == "__main__":
    unittest.main()
