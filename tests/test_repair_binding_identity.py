# Project fingerprint: sha256:3b1b65c2fbef798c170b269728b2ae552a31c850253887f9d3f716e70f954c77

"""Independent public identity controls for selective repair integration."""
import json
import tempfile
from pathlib import Path

from tests.agent_memory_test_base import AgentMemoryTestBase


class RepairBindingIdentityTests(AgentMemoryTestBase):
    def calls(self, sources):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, text in sources.items():
                (root / name).write_text(text)
            self.run_memory(root, "learn-path", "--path", ".")
            symbols = {row["id"]: row for row in self.list_records(root, "code-symbol")}
            edges = self.list_records(root, "memory-edge")
            return {
                (symbols[row["source_id"]]["qualified_name"],
                 symbols[row["target_id"]]["file_path"],
                 symbols[row["target_id"]]["qualified_name"])
                for row in edges if row["relation"] == "calls"
                and row["source_type"] == row["target_type"] == "code_symbol"
            }

    def test_alias_uses_original_name_inside_exact_module(self):
        sources = {
            "Library.ts": "export function paintLine() {}\nexport function renderLine() {}\n",
            "Caller.ts": "import { paintLine as renderLine } from './Library'\n"
                         "export function run() { renderLine() }\n",
        }
        self.assertEqual({("run", "Library.ts", "paintLine")}, self.calls(sources))

    def test_missing_alias_target_cannot_fall_back_to_foreign_module(self):
        self.assertEqual(set(), self.calls({
            "Library.ts": "export function unrelated() {}\n",
            "Elsewhere.ts": "export function paintLine() {}\nexport function renderLine() {}\n",
            "Caller.ts": "import { paintLine as renderLine } from './Library'\n"
                         "export function run() { renderLine() }\n",
        }))

    def test_aliases_keep_two_exact_module_destinations(self):
        sources = {name + ".ts": "export function paintLine() {}\n" for name in ("One", "Two")}
        sources["Caller.ts"] = (
            "import { paintLine as first } from './One'\n"
            "import { paintLine as second } from './Two'\n"
            "export function run() { first(); second() }\n"
        )
        self.assertEqual({("run", "One.ts", "paintLine"), ("run", "Two.ts", "paintLine")},
                         self.calls(sources))

    def test_shadowed_alias_does_not_bind_import(self):
        for declaration in (
            "run(renderLine: () => void) { renderLine() }",
            "run() { const renderLine = local; renderLine() }",
            "run() { function renderLine() {} renderLine() }",
        ):
            with self.subTest(declaration=declaration):
                calls = self.calls({
                    "Library.ts": "export function paintLine() {}\nexport function renderLine() {}\n",
                    "Caller.ts": "import { paintLine as renderLine } from './Library'\n"
                                 "export class Caller {\n  " + declaration + "\n}\n",
                })
                self.assertFalse(any(path == "Library.ts" for _, path, _ in calls))

    def test_comment_field_type_cannot_rebind_declared_owner(self):
        self.assertEqual({("Caller.run", "Stores.ts", "RealStore.read")}, self.calls({
            "Stores.ts": "export class RealStore {\n  read() {}\n}\n"
                         "export class FakeStore {\n  read() {}\n}\n",
            "Caller.ts": "import { RealStore, FakeStore } from './Stores'\n"
                         "export class Caller {\n  store: RealStore\n  /*\n"
                         "  store: FakeStore\n  */\n  run() {\n    this.store.read()\n  }\n}\n",
        }))
