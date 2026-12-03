# Project fingerprint: sha256:3b1b65c2fbef798c170b269728b2ae552a31c850253887f9d3f716e70f954c77
"""Independent Development controls for snapshot integration on current main."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from tests.agent_memory_test_base import AgentMemoryTestBase

FIXTURES = json.loads(Path(__file__).with_name("core18_public_fixtures.json").read_text())


class Core18PublicHandoffTests(AgentMemoryTestBase):
    def learn(self, name):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        project = Path(temporary.name) / "source"
        project.mkdir()
        for filename, source in FIXTURES["sources"][name].items():
            (project / filename).write_text(source)
        self.run_memory(project, "learn-path", "--path", ".", "--json")
        return project

    def assert_complete_pair(self, query):
        project = self.learn("pair")
        payload = json.loads(self.run_memory(project, "context", "--query", query,
                                             "--compact", "--json").stdout)
        anchors = payload["query_handoff"]["code_anchors"]
        excerpts = [excerpt for anchor in anchors for excerpt in anchor.get("source_excerpts", [])]
        self.assertEqual([(2, 10), (11, 19)],
                         [(row["start_line"], row["end_line"]) for row in excerpts])
        source = (project / "Owner.ts").read_text().splitlines()
        for excerpt in excerpts:
            self.assertEqual("\n".join(source[excerpt["start_line"] - 1:excerpt["end_line"]]),
                             excerpt["content"])

    def test_existing_same_owner_portfolio_retains_full_guard_bodies(self):
        self.assert_complete_pair("Inspect both startPreview and stopPreview guard.")

    def test_named_pair_survives_third_file_competition(self):
        # This verifies the primary owner's pair, not coverage of the third target.
        self.assert_complete_pair("Inspect both startPreview and stopPreview and unrelated guard.")

    def test_public_symbol_list_does_not_report_comment_or_literal_operations(self):
        project = self.learn("operations")
        symbols = json.loads(self.run_memory(project, "list", "--type", "code-symbol",
                                             "--limit", "100", "--json").stdout)
        method = next(row for row in symbols if row["symbol"] == "fetchRecord")
        operations = [row for row in json.loads(method["mechanism_evidence"])
                      if row["kind"] == "operation"]
        self.assertEqual([("call:realport.loadrecord", 7)],
                         [(row["detail"], row["line"]) for row in operations])
