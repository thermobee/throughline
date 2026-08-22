"""The browser and the server must agree.

plan.js reimplements clause matching and the topological sort so the questionnaire can
run without sending answers anywhere. Two implementations of one rule is a real risk,
so both are run over the same fixtures and compared.

Requires node. Skipped, loudly, when it is absent.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

from throughline.checks import run_checks, surfaced_nodes
from throughline.content import load_corpus
from throughline.graph import build_sequence
from throughline.site import graph_payload

from fixtures import SCENARIOS

import datetime as dt

REPO_ROOT = Path(__file__).resolve().parents[1]
PLAN_JS = REPO_ROOT / "static" / "plan.js"

# plan.js is written for a browser: it reaches for fetch, document and window at load.
# This harness supplies just enough of each to import it and call the internals.
HARNESS = """
const fs = require('fs');
const graph = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const scenarios = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));

let handlers = {};
const stubForm = {
  addEventListener: (name, fn) => { handlers[name] = fn; },
  _answers: {}
};
const stubPlan = { innerHTML: '' };

global.document = { getElementById: (id) => (id === 'questionnaire' ? stubForm : stubPlan) };
global.window = { setTimeout: setTimeout };
global.fetch = () => Promise.resolve({ json: () => Promise.resolve(graph) });
global.FormData = function () {
  const entries = Object.entries(stubForm._answers);
  return { forEach: (fn) => entries.forEach(([k, v]) => fn(v, k)) };
};

require(process.argv[4]);

setTimeout(() => {
  const out = scenarios.map((s) => {
    stubForm._answers = s.answers;
    handlers['change']();
    const html = stubPlan.innerHTML;
    const checks = (html.match(/class="check sev-[a-z]+"/g) || []).length;
    const steps = [...html.matchAll(/<h3><a href="\\/programs\\/([^\\/]+)\\//g)].map((m) => m[1]);
    const linkOnly = [...html.matchAll(/<p class="links">[\\s\\S]*?<\\/p>/g)].length;
    return { name: s.name, steps, checkCount: checks - linkOnly * 0 };
  });
  console.log(JSON.stringify(out));
}, 50);
"""


class TestBrowserServerParity(unittest.TestCase):
    def setUp(self):
        self.node = shutil.which("node")
        if not self.node:
            self.skipTest("node not installed; browser/server parity unverified")
        self.corpus = load_corpus()

    def test_sequences_match(self):
        import tempfile

        today = dt.date.today()
        payload = graph_payload(self.corpus, today)

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "graph.json").write_text(json.dumps(payload))
            (tmp / "scenarios.json").write_text(json.dumps(SCENARIOS))
            (tmp / "harness.js").write_text(HARNESS)

            result = subprocess.run(
                [self.node, str(tmp / "harness.js"), str(tmp / "graph.json"),
                 str(tmp / "scenarios.json"), str(PLAN_JS)],
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            browser = {entry["name"]: entry["steps"] for entry in json.loads(result.stdout)}

        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario["name"]):
                answers = scenario["answers"]
                nodes = surfaced_nodes(self.corpus, answers)
                expected = [s.node.id for s in build_sequence(self.corpus, [n.id for n in nodes], answers)]
                self.assertEqual(
                    expected, browser[scenario["name"]],
                    "plan.js and graph.py disagree, which means the site shows one order "
                    "and the tests verify another",
                )


if __name__ == "__main__":
    unittest.main()
