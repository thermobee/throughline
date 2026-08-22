"""Freshness pipeline tests. No network: the network path is exercised by running
`python -m throughline fresh`, but the logic must be testable without it."""

import datetime as dt
import unittest

from throughline.content import Source, load_corpus
from throughline.pipeline.extract import figures, to_text
from throughline.pipeline.fetch import CADENCE_DAYS, due
from throughline.pipeline.report import claims_citing, render_report
from throughline.pipeline.fetch import FetchResult


def a_source(**overrides) -> Source:
    base = dict(
        id="test", title="t", url="https://example.invalid/", publisher="p",
        tier=1, format="html", cadence="ad-hoc", retrieved=dt.date(2026, 1, 1),
    )
    base.update(overrides)
    return Source(**base)


class TestExtraction(unittest.TestCase):
    def test_scripts_and_styles_are_dropped(self):
        html = "<html><head><style>a{color:red}</style></head><body><script>x=1</script><p>Real text</p></body></html>"
        self.assertEqual(to_text(html), "Real text")

    def test_volatile_tokens_do_not_register_as_change(self):
        """Cache hashes and request timestamps change on every fetch. If they counted,
        every page would flag every day and the queue would be worthless."""
        first = to_text('<p>Amount is $200</p><span>2026-08-21T10:00:00Z</span><i>a3f1c9d84b2e7f60a3f1c9d84b2e7f60</i>')
        second = to_text('<p>Amount is $200</p><span>2026-08-22T11:30:00Z</span><i>ffffc9d84b2e7f60a3f1c9d84b2e7fff</i>')
        self.assertEqual(first, second)

    def test_figures_are_extracted(self):
        found = figures("The maximum is $200 per month, deductible about 4% of income.")
        self.assertIn("$200", found)
        self.assertIn("4%", found)

    def test_a_changed_amount_is_visible(self):
        before = figures(to_text("<p>maximum $200 per month</p>"))
        after = figures(to_text("<p>maximum $215 per month</p>"))
        self.assertEqual(after - before, {"$215"})
        self.assertEqual(before - after, {"$200"})


class TestCadence(unittest.TestCase):
    def test_never_fetched_is_always_due(self):
        self.assertTrue(due(a_source(), dt.date(2026, 8, 21), {}))

    def test_cadence_governs_the_interval(self):
        """build-doc.md s9: tuned to the change cadence, not run uniformly."""
        today = dt.date(2026, 8, 21)
        manifest = {"test": {"fetched": (today - dt.timedelta(days=3)).isoformat()}}
        self.assertTrue(due(a_source(cadence="continuous"), today, manifest))
        self.assertFalse(due(a_source(cadence="ad-hoc"), today, manifest))
        self.assertFalse(due(a_source(cadence="static"), today, manifest))

    def test_every_declared_cadence_is_implemented(self):
        corpus = load_corpus()
        for source in corpus.sources.values():
            with self.subTest(source=source.id):
                self.assertIn(source.cadence, CADENCE_DAYS)


class TestClaimSupport(unittest.TestCase):
    """DECISIONS.md D54/D55: a claim must be carried by the page it cites."""

    def setUp(self):
        self.corpus = load_corpus()

    def test_unconfirmed_claims_are_withheld_whatever_the_dates(self):
        today = dt.date(2026, 8, 21)
        for node, claim in self.corpus.claims():
            if claim.support != "confirmed":
                with self.subTest(claim=claim.id):
                    self.assertFalse(claim.is_stale(today))  # fresh by date
                    self.assertIn("Withheld", claim.display_value(today))  # withheld anyway

    def test_claim_check_reports_a_figure_missing_from_its_source(self):
        from throughline.pipeline.report import unsupported_claims

        reported = unsupported_claims(self.corpus)
        # Whatever it finds, anything it reports must be flagged in content already.
        for line in reported:
            self.assertIn("already marked unconfirmed", line, f"unflagged defect: {line}")


class TestReport(unittest.TestCase):
    def setUp(self):
        self.corpus = load_corpus()

    def test_report_names_what_breaks(self):
        """A caseworker reading a diff needs to know which assertions depend on it."""
        citing = claims_citing(self.corpus, "cdb-amount-canada-ca")
        self.assertTrue(citing)
        self.assertTrue(any("cdb-max-monthly" in c for c in citing))

    def test_report_never_claims_to_have_published(self):
        """build-doc.md s10.3: never auto-publish."""
        result = FetchResult("cdb-canada-ca", "https://example.invalid/", True, 200,
                             "abc", True, ["$215"], ["$200"])
        report = render_report(self.corpus, [result], dt.date(2026, 8, 21))
        self.assertIn("Nothing below has been published", report)
        self.assertIn("FIGURES MOVED", report)
        self.assertIn("$215", report)
        self.assertNotIn("updated content", report.lower())

    def test_quiet_run_says_so(self):
        """Quiet means nothing fetched changed AND no claim is unsupported. The live
        corpus currently has one unsupported claim, so an empty corpus is used to
        exercise the quiet path."""
        from throughline.content import Corpus

        empty = Corpus(nodes={}, sources={}, checks=[], questions=[], scripts={})
        self.assertIn("No change. No action.", render_report(empty, [], dt.date(2026, 8, 21)))

    def test_a_live_unsupported_claim_keeps_the_run_noisy(self):
        report = render_report(self.corpus, [], dt.date(2026, 8, 21))
        self.assertIn("CLAIMS NOT FOUND ON THE PAGE THEY CITE", report)
        self.assertNotIn("No change. No action.", report)


if __name__ == "__main__":
    unittest.main()
