# Project fingerprint: sha256:3b1b65c2fbef798c170b269728b2ae552a31c850253887f9d3f716e70f954c77

"""Development fixtures for reviewing repair history against the current main."""
import json
import tempfile
from pathlib import Path

from tests.agent_memory_test_base import AgentMemoryTestBase
from tools.agent_memory_runtime.semantic_ecma import parse_source
from tools.agent_memory_runtime.storage import resolve_project


class RepairPublicContracts(AgentMemoryTestBase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = (Path(temporary.name) / "project").resolve()
        self.root.mkdir()

    def learn(self, sources):
        for name, source in sources.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(source)
        self.run_memory(self.root, "learn-path", "--path", ".")

    def symbols(self):
        return self.list_records(self.root, "code-symbol")

    def relations(self):
        names = {row["id"]: row["qualified_name"] for row in self.symbols()}
        return {
            (names[row["source_id"]], row["relation"], names[row["target_id"]])
            for row in self.list_records(self.root, "memory-edge")
            if row["source_type"] == row["target_type"] == "code_symbol"
            and row["source_id"] in names and row["target_id"] in names
        }

    def test_public_decorated_state_keeps_field_name_and_read_edge(self):
        self.learn({"Panel.ets": """export class Panel {
  @State private readonly expanded: boolean = false
  read(): boolean {
    return this.expanded
  }
}
"""})
        states = [row["qualified_name"] for row in self.symbols()
                  if row["symbol_type"] == "state"]
        self.assertEqual(["Panel.expanded"], states)
        self.assertIn(("Panel.read", "reads_state", "Panel.expanded"), self.relations())

    def test_public_equality_is_a_state_read(self):
        self.learn({"Panel.ets": """export class Panel {
  @State count: number = 0
  equal(): boolean {
    return this.count === 2
  }
  assign(): void {
    this.count = 3
  }
}
"""})
        edges = self.relations()
        self.assertIn(("Panel.equal", "reads_state", "Panel.count"), edges)
        self.assertNotIn(("Panel.equal", "writes_state", "Panel.count"), edges)
        self.assertIn(("Panel.assign", "writes_state", "Panel.count"), edges)

    def test_public_noncode_does_not_create_state_edges_or_behavior_hints(self):
        self.learn({"Panel.ets": """export class Panel {
  @State count: number = 0
  literal(): string {
    return 'if (!ready) { return } this.count = 2'
  }
  comment(): void {
    // this.count = 2
  }
  assign(): void {
    this.count = 3
  }
}
"""})
        edges = self.relations()
        for method in ("Panel.literal", "Panel.comment"):
            self.assertFalse(any(source == method and kind in {"reads_state", "writes_state"}
                                 for source, kind, _ in edges))
            row = next(row for row in self.symbols() if row["qualified_name"] == method)
            self.assertFalse({"statewrite", "guardreturn"} & set(row["method_evidence"].split()))
        self.assertIn(("Panel.assign", "writes_state", "Panel.count"), edges)

    def test_public_noncode_does_not_declare_state(self):
        self.learn({"Panel.ets": """export class Panel {
  /*
  @State phantom: number = 0
  */
  @State actual: number = 0
  read(): number {
    return this.actual
  }
}
"""})
        self.assertEqual(["Panel.actual"], [row["qualified_name"] for row in self.symbols()
                                          if row["symbol_type"] == "state"])

    def test_public_literal_member_callback_is_not_an_owner(self):
        self.learn({"Panel.ets": """@Component
struct Panel {
  guide: string = `
    .onClick(() => { phantom() })
  `
  build() {
    Button('Run').onClick(() => {
      this.run()
    })
  }
  run() {}
}
"""})
        self.assertEqual([(7, 9)], [(row["start_line"], row["end_line"])
                                   for row in self.symbols() if row["symbol"] == "onClick"])
        handoff = json.loads(self.run_memory(
            self.root, "context", "--query", "Locate Panel.onClick source.", "--json"
        ).stdout)["query_handoff"]
        for anchor in handoff["code_anchors"]:
            if anchor.get("symbol") == "onClick":
                self.assertNotEqual(4, anchor.get("start_line"))

    def test_public_comment_import_does_not_create_call_edge(self):
        self.learn({
            "Service.ts": "export function fetchData() { return 1 }\n",
            "Caller.ts": """/*
import { fetchData } from './Service'
*/
export function run() {
  return fetchData()
}
""",
        })
        self.assertNotIn(("run", "calls", "fetchData"), self.relations())

    def test_public_entry_does_not_traverse_commented_import(self):
        for name, source in {
            "Entry.ts": "/*\nimport { ghost } from './Ghost'\n*/\nexport function run() {}\n",
            "Ghost.ts": "export function ghost() {}\n",
        }.items():
            (self.root / name).write_text(source)
        self.run_memory(self.root, "learn-entry", "--entry", "Entry.ts", "--depth", "2")
        self.assertEqual({"Entry.ts"}, self.list_code_files(self.root))

    def test_public_semantic_ranges_use_physical_lines(self):
        self.learn({"Store.ts": """export class Store {
  label = 'display label'
  save(value: string): string {
    return value.trim()
  }
}
"""})
        row = next(row for row in self.symbols() if row["qualified_name"] == "Store.save")
        self.assertEqual((3, 5), (row["start_line"], row["end_line"]))
        self.assertIn("trim", row["method_evidence"].split())
        handoff = json.loads(self.run_memory(
            self.root, "context", "--query", "Locate Store.save source.", "--compact", "--json"
        ).stdout)["query_handoff"]
        ranges = [item for anchor in handoff["code_anchors"]
                  for item in anchor.get("source_ranges", []) if item["symbol"] == "save"]
        self.assertTrue(ranges)
        self.assertTrue(all((item["start_line"], item["end_line"]) == (3, 5) for item in ranges))

    def test_local_await_keeps_real_unknowns_without_duplicate_this_receiver(self):
        source = """export class Worker {
  async helper(): Promise<void> {}
  async run(): Promise<void> {
    await this.helper()
    await this.missing()
    await this.service.load()
  }
}
"""
        project = resolve_project(str(self.root), str(self.memory_home(self.root)))
        parsed = parse_source(project, self.root / "Worker.ts", source, "TypeScript", False)
        self.assertEqual(["missing", "service.load"], [gap["symbol"] for gap in parsed.gaps
                                                       if gap["kind"] == "unresolved_await_target"])
