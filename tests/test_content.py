import datetime as dt
import unittest

from throughline.content import load_corpus
from throughline.validate import errors, validate


class TestContent(unittest.TestCase):
    def setUp(self):
        self.corpus = load_corpus()

    def test_content_validates(self):
        found = errors(validate(self.corpus))
        self.assertEqual(found, [], "\n".join(str(f) for f in found))

    def test_every_claim_has_a_source_and_a_date(self):
        """build-doc.md s7: never state a dollar figure without a date and a source."""
        for node, claim in self.corpus.claims():
            with self.subTest(claim=f"{node.id}/{claim.id}"):
                self.assertIn(claim.source, self.corpus.sources)
                self.assertIsInstance(claim.verified, dt.date)
                self.assertIsInstance(claim.effective, dt.date)

    def test_no_figure_is_asserted_from_application_code(self):
        """build-doc.md s10.2: no hardcoded figures anywhere in application code."""
        import re
        from pathlib import Path

        package = Path(__file__).resolve().parents[1] / "src" / "throughline"
        money = re.compile(r"\$\s?\d")
        for path in package.rglob("*.py"):
            for number, line in enumerate(path.read_text().splitlines(), start=1):
                if money.search(line) and "example" not in line.lower():
                    self.fail(f"dollar figure in code at {path.name}:{number}: {line.strip()}")

    def test_stale_claims_are_withheld_not_quoted(self):
        """build-doc.md s9: a stale figure is worse than no figure."""
        today = dt.date(2030, 1, 1)  # far future: everything is stale
        for node, claim in self.corpus.claims():
            with self.subTest(claim=claim.id):
                self.assertNotEqual(claim.display_value(today), claim.value)

    def test_annual_claims_declare_their_adjustment_date(self):
        """DECISIONS-ON-OPEN-QUESTIONS D5: an indexed figure with no known adjustment
        date is one the freshness pipeline cannot do its job for."""
        for node, claim in self.corpus.claims():
            if claim.volatile == "annual":
                with self.subTest(claim=f"{node.id}/{claim.id}"):
                    self.assertIsNotNone(claim.next_adjustment)
                    self.assertGreater(claim.next_adjustment, claim.verified)

    def test_staleness_keys_on_the_adjustment_date_not_age(self):
        odsp = self.corpus.nodes["odsp"]
        claim = next(c for c in odsp.claims if c.id == "odsp-single-max")
        # Fresh the day of the next adjustment, stale the day after, however recently
        # it was verified.
        self.assertFalse(claim.is_stale(claim.next_adjustment))
        self.assertTrue(claim.is_stale(claim.next_adjustment + dt.timedelta(days=1)))

    def test_sources_are_permalinks_not_indexes(self):
        """DECISIONS-ON-OPEN-QUESTIONS D7: a citation that requires the reader to go
        hunting is not a citation."""
        from throughline.validate import _sources_are_permalinks

        self.assertEqual(_sources_are_permalinks(self.corpus), [])

    def test_unreviewed_scripts_are_not_published(self):
        """DECISIONS-ON-OPEN-QUESTIONS D6."""
        for script in self.corpus.scripts.values():
            if script.clinical_review != "approved":
                with self.subTest(script=script.id):
                    self.assertFalse(script.publishable)
                    for node in self.corpus.nodes.values():
                        self.assertNotIn(script, self.corpus.scripts_for(node.id))

    def test_satisfied_state_is_data_not_code(self):
        """DECISIONS-ON-OPEN-QUESTIONS D10: no hardcoded node ids in the evaluator."""
        import inspect

        from throughline import checks, graph

        for module in (graph, checks):
            source = inspect.getsource(module)
            for node_id in ("\"dtc\"", "'dtc'", "\"odsp\"", "'odsp'", "file-tax-return"):
                self.assertNotIn(
                    node_id, source,
                    f"{module.__name__} hardcodes a node id; it belongs in satisfied_when",
                )
        self.assertTrue(self.corpus.nodes["dtc"].satisfied_when)

    def test_gateway_node_actually_gates_something(self):
        for node in self.corpus.nodes.values():
            if node.gateway:
                dependents = [n for n in self.corpus.nodes.values() if node.id in n.requires]
                self.assertTrue(dependents, f"{node.id} claims gateway status but gates nothing")

    def test_dtc_unlocks_the_chain_the_build_doc_describes(self):
        """build-doc.md s5.1 lists what DTC approval unlocks."""
        unlocked = {n.id for n in self.corpus.nodes.values() if "dtc" in n.requires}
        for expected in ("cdb", "rdsp", "child-disability-benefit",
                         "cwb-disability-supplement", "on-disability-amount"):
            self.assertIn(expected, unlocked)

    def test_prose_never_asserts_an_unclaimed_figure(self):
        """A figure in prose is invisible to the freshness pipeline and cannot be
        withheld when it goes stale. build-doc.md s7, s9."""
        from throughline.pipeline.extract import figures

        for node in self.corpus.nodes.values():
            claimed = {f for claim in node.claims for f in figures(claim.value)}
            with self.subTest(node=node.id):
                self.assertEqual(
                    figures(node.body) - claimed, set(),
                    f"{node.id} states a figure in prose that is not a dated, sourced claim",
                )

    def test_every_program_links_out(self):
        """build-doc.md s7: not the system of record. Always link out."""
        for node in self.corpus.nodes.values():
            with self.subTest(node=node.id):
                self.assertTrue(node.sources, f"{node.id} cites no official page")


if __name__ == "__main__":
    unittest.main()
