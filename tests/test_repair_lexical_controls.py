# Project fingerprint: sha256:3b1b65c2fbef798c170b269728b2ae552a31c850253887f9d3f716e70f954c77

"""Compatibility controls for the reviewed lexical producer fixes."""
import unittest
from types import SimpleNamespace

from tools.agent_memory_runtime.callable_behavior_hints import callable_behavior_hints
from tools.agent_memory_runtime.ecma_callback_mask import callback_mask_lines
from tools.agent_memory_runtime.ecma_import_lexical import admitted_import_matches, admitted_module_specs
from tools.agent_memory_runtime.ecma_state_access import state_accesses
from tools.agent_memory_runtime.semantic_ecma import IMPORT_RE, DEFAULT_IMPORT_RE
from tools.agent_memory_runtime.semantic_models import physical_source_lines


class RepairLexicalControls(unittest.TestCase):
    def test_unknown_syntax_preserves_legacy_extraction(self):
        for prefix in ("const x = a / b;", "const r = /quote/;", "const s = `${value}`;",
                       "const s = 'unfinished", "/* unfinished"):
            with self.subTest(prefix=prefix):
                source = prefix + "\nthis.count = 2"
                self.assertIsNone(callback_mask_lines(source.splitlines()))
                self.assertEqual([("count", "writes_state", 0.95, "state assignment")],
                                 list(state_accesses(source, ["count"])))
                imports = "/*\nimport { sample } from './Sample'\n*/\n" + prefix
                matches = admitted_import_matches(imports, (IMPORT_RE, DEFAULT_IMPORT_RE))
                self.assertEqual([match.groups() for match in IMPORT_RE.finditer(imports)],
                                 [match.groups() for match in matches[0]])

    def test_mask_accepts_both_physical_lines_and_retained_terminators(self):
        lines = ["/* comment\n", "still comment */\r\n", "real()\n"]
        mask = callback_mask_lines(lines)
        self.assertEqual(3, len(mask))
        self.assertEqual("real()", mask[2])
        self.assertEqual(mask, callback_mask_lines([line.rstrip("\r\n") for line in lines]))

    def test_real_assignments_guards_and_other_languages_remain_supported(self):
        entity = SimpleNamespace(name="run", file_path="Sample.ts")
        self.assertIn("statewrite", callable_behavior_hints(entity, "run() { this.value = 'pending' }"))
        self.assertIn("guardreturn", callable_behavior_hints(entity, "run() { if (bad) { return 'invalid' } }"))
        for operator in ("==", "===", "!=", "!==", "<="):
            self.assertEqual([("count", "reads_state", 0.9, "state read")],
                             list(state_accesses("return this.count " + operator + " 2", ["count"])))
        self.assertNotIn("statewrite", callable_behavior_hints(entity, "run() { return this.count === 2 }"))
        entity.file_path = "Sample.py"
        self.assertIn("statewrite", callable_behavior_hints(entity, "run() { return 'this.count = 2' }"))

    def test_import_admission_keeps_exact_capture_and_real_dependencies(self):
        source = "/*\nimport { fake } from './Fake'\n*/\nimport { real as local } from './Real'\n"
        matches = admitted_import_matches(source, (IMPORT_RE, DEFAULT_IMPORT_RE))
        self.assertEqual([(" real as local ", "./Real")], [match.groups() for match in matches[0]])
        self.assertEqual(["./Real"], admitted_module_specs(source))
        for match in matches[0]:
            self.assertEqual(match.group(), source[match.start():match.end()])

    def test_physical_line_coordinates_and_empty_files(self):
        for source, expected in (("", []), ("\n", [""]), ("a\n\n", ["a", ""]),
                                 ("a\rb\r\nc", ["a", "b", "c"]),
                                 ("a\u2028b\u2029c", ["a\u2028b\u2029c"])):
            self.assertEqual(expected, physical_source_lines(source))
