"""The `freshness` package on its own terms.

It is meant to be liftable into another project. These tests use no Throughline content
and assert that it stays that way.
"""

import datetime as dt
import unittest
from pathlib import Path

from freshness import Claim, StalenessPolicy, claims_against_snapshots, prose_figures_not_claimed
from freshness.extract import figures, to_text
from freshness.model import WITHHELD_STALE, WITHHELD_UNSUPPORTED

TODAY = dt.date(2026, 8, 22)


class TestIndependence(unittest.TestCase):
    def test_freshness_does_not_import_throughline(self):
        """The whole point of the extraction. If this fails, it is not reusable."""
        package = Path(__file__).resolve().parents[1] / "src" / "freshness"
        for path in package.rglob("*.py"):
            text = path.read_text()
            self.assertNotIn("throughline", text, f"{path.name} refers to the host project")

    def test_freshness_knows_nothing_about_the_domain(self):
        """Whole words: a substring check flags 'cra' inside 'scrape' and similar."""
        import re

        package = Path(__file__).resolve().parents[1] / "src" / "freshness"
        domain = re.compile(r"\b(ontario|odsp|dtc|cdb|cra|benefits?|disability)\b", re.I)
        for path in package.rglob("*.py"):
            found = sorted(set(domain.findall(path.read_text())))
            self.assertEqual(found, [], f"{path.name} mentions {found}")


class TestStaleness(unittest.TestCase):
    def test_indexed_figures_key_on_the_adjustment_date(self):
        claim = Claim(id="c", value="$204.20", source="s", verified=dt.date(2026, 8, 22),
                      volatile="annual", next_adjustment=dt.date(2027, 7, 1))
        self.assertFalse(claim.is_stale(dt.date(2027, 7, 1)))
        self.assertTrue(claim.is_stale(dt.date(2027, 7, 2)))

    def test_a_recently_checked_figure_can_still_be_stale(self):
        """The case age-based decay misses entirely."""
        claim = Claim(id="c", value="$200", source="s", verified=dt.date(2026, 6, 30),
                      volatile="annual", next_adjustment=dt.date(2026, 7, 1))
        self.assertEqual((TODAY - claim.verified).days, 53)  # checked seven weeks ago
        self.assertTrue(claim.is_stale(TODAY))

    def test_undated_figures_fall_back_to_age(self):
        policy = StalenessPolicy(stale_after_days=10)
        claim = Claim(id="c", value="$50", source="s", verified=TODAY - dt.timedelta(days=11))
        self.assertTrue(claim.is_stale(TODAY, policy))
        self.assertFalse(claim.is_stale(TODAY - dt.timedelta(days=2), policy))

    def test_withholding_beats_asserting(self):
        stale = Claim(id="c", value="$200", source="s", verified=dt.date(2020, 1, 1))
        self.assertEqual(stale.display_value(TODAY), WITHHELD_STALE)
        unsupported = Claim(id="c", value="$1", source="s", verified=TODAY, support="unconfirmed")
        self.assertEqual(unsupported.display_value(TODAY), WITHHELD_UNSUPPORTED)

    def test_unsupported_outranks_freshness(self):
        """A figure nobody has found on the cited page is withheld however new it is."""
        claim = Claim(id="c", value="$1", source="s", verified=TODAY, support="unconfirmed")
        self.assertFalse(claim.is_stale(TODAY))
        self.assertIn("Withheld", claim.display_value(TODAY))


class TestVerify(unittest.TestCase):
    def setUp(self):
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_a_figure_absent_from_its_page_is_reported(self):
        (self.dir / "src.txt").write_text("this page states no amounts at all")
        claim = Claim(id="c", value="$204.20", source="src", verified=TODAY)
        unsupported, unverifiable = claims_against_snapshots([claim], self.dir)
        self.assertEqual(unverifiable, [])
        self.assertEqual(unsupported[0].missing, ("$204.20",))

    def test_a_figure_present_on_its_page_passes(self):
        (self.dir / "src.txt").write_text("the maximum is $204.20 per month")
        claim = Claim(id="c", value="$204.20", source="src", verified=TODAY)
        self.assertEqual(claims_against_snapshots([claim], self.dir), ([], []))

    def test_an_unread_page_is_unverifiable_not_passing(self):
        claim = Claim(id="c", value="$204.20", source="never-fetched", verified=TODAY)
        unsupported, unverifiable = claims_against_snapshots([claim], self.dir)
        self.assertEqual(unsupported, [])
        self.assertEqual(unverifiable[0].source_id, "never-fetched")

    def test_non_numeric_claims_are_skipped(self):
        claim = Claim(id="c", value="August 1 to July 31", source="src", verified=TODAY)
        self.assertEqual(claims_against_snapshots([claim], self.dir), ([], []))


class TestProseRule(unittest.TestCase):
    def test_a_figure_only_in_prose_is_caught(self):
        self.assertEqual(
            prose_figures_not_claimed("we pay $200 a month", ["$204.20/month"]), {"$200"}
        )

    def test_prose_may_repeat_a_claimed_figure(self):
        self.assertEqual(
            prose_figures_not_claimed("we pay $204.20 a month", ["$204.20/month"]), set()
        )


class TestExtract(unittest.TestCase):
    def test_volatile_tokens_do_not_read_as_change(self):
        a = to_text('<p>$204.20</p><span>2026-08-21T10:00:00Z</span>')
        b = to_text('<p>$204.20</p><span>2026-08-22T11:30:00Z</span>')
        self.assertEqual(a, b)

    def test_bare_integers_are_not_figures(self):
        self.assertEqual(figures("call 1 800 555 0199 in 2026"), set())


if __name__ == "__main__":
    unittest.main()
