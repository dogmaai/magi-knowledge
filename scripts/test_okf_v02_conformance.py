#!/usr/bin/env python3
"""Regression tests for the bundle's zero-dep OKF v0.2 parser and lint rules."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from okf_common import parse_frontmatter  # noqa: E402
from okf_lint import _check_attested_computation, _check_provenance  # noqa: E402


VALID_ATTESTED_DOC = """---
type: Attested Computation
runtime: bigquery
parameters:
  - { name: year, type: integer, required: true }
  - name: window
    type: string
    required: false
executor:
  resource: references/skills/run-on-bq.md
  receipt: [job_id, executed_sql, result]
attester:
  resource: references/attesters/revenue.py
sources:
  - id: rev-policy
    resource: https://example.com/revenue-policy
    author: human:jun
    usage_count: 5000
    last_modified: 2026-05-30T00:00:00Z
    usage_window:
      from: 2026-06-01T00:00:00Z
      to: 2026-06-30T00:00:00Z
generated: { by: devin/cloud, at: 2026-12-08T00:00:00Z }
---

# Computation

```sql
SELECT SUM(amount) AS revenue
FROM finance.recognized_revenue
WHERE fiscal_year = @year
```
"""

TAB_INDENTED_DOC = "---\nparent:\n\tchild: 1\n---\n"
ANCHOR_DOC = "---\na: &x 1\n---\n"
REPO_ROOT = Path(__file__).resolve().parents[1]


def assert_workbench_parser_error(testcase, text: str, message: str) -> None:
    source = json.dumps(text)
    script = (
        "import { parseFrontmatter } from './scripts/okf_frontmatter.mjs';\n"
        f"const text = {source};\n"
        "try {\n"
        "  parseFrontmatter(text);\n"
        "  console.log('NO_ERROR');\n"
        "  process.exit(1);\n"
        "} catch (error) {\n"
        "  console.log(`ERR:${error.message}`);\n"
        "}\n"
    )
    result = subprocess.run(
        ["node", "--input-type=module", "--eval", script],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    testcase.assertEqual(result.returncode, 0, result.stderr)
    testcase.assertIn(message, result.stdout)


class TestBlockYamlParser(unittest.TestCase):
    def test_nested_sources_parameters_and_executor_parse(self):
        fm, body = parse_frontmatter(VALID_ATTESTED_DOC)

        self.assertEqual(fm["type"], "Attested Computation")
        self.assertEqual(fm["parameters"][0], {"name": "year", "type": "integer", "required": True})
        self.assertEqual(fm["parameters"][1]["name"], "window")
        self.assertEqual(fm["executor"]["receipt"], ["job_id", "executed_sql", "result"])
        self.assertEqual(fm["sources"][0]["usage_window"]["from"], "2026-06-01T00:00:00Z")
        self.assertIn("SELECT SUM(amount)", body)

    def test_multiple_sequence_entries_parse_independently(self):
        fm, _ = parse_frontmatter(
            "---\n"
            "type: Metric\n"
            "sources:\n"
            "  - id: first\n"
            "    resource: https://example.com/first\n"
            "  - id: second\n"
            "    resource: https://example.com/second\n"
            "---\n"
            "body\n"
        )

        self.assertEqual(
            fm["sources"],
            [
                {"id": "first", "resource": "https://example.com/first"},
                {"id": "second", "resource": "https://example.com/second"},
            ],
        )

    def test_scalar_sequence_item_still_parses(self):
        fm, _ = parse_frontmatter(
            "---\n"
            "type: Metric\n"
            "tags:\n"
            "  - finance\n"
            "  - revenue\n"
            "---\n"
        )

        self.assertEqual(fm["tags"], ["finance", "revenue"])

    def test_url_scalar_in_block_sequence_is_not_misread_as_mapping(self):
        fm, _ = parse_frontmatter(
            "---\n"
            "type: Metric\n"
            "links:\n"
            "  - https://example.com/first\n"
            "---\n"
        )

        self.assertEqual(fm["links"], ["https://example.com/first"])

    def test_unexpected_nested_block_after_scalar_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unexpected nested block"):
            parse_frontmatter(
                "---\n"
                "type: Metric\n"
                "title: bad\n"
                "  unexpected: nesting\n"
                "---\n"
            )

    def test_tab_indentation_is_rejected_by_python_parser(self):
        with self.assertRaisesRegex(ValueError, "tab indentation is unsupported"):
            parse_frontmatter(TAB_INDENTED_DOC)

    def test_tab_indentation_is_rejected_by_workbench_parser(self):
        assert_workbench_parser_error(self, TAB_INDENTED_DOC, "tab indentation is unsupported")

    def test_anchor_is_rejected_by_python_parser(self):
        with self.assertRaisesRegex(ValueError, "anchors and aliases are unsupported"):
            parse_frontmatter(ANCHOR_DOC)

    def test_anchor_is_rejected_by_workbench_parser(self):
        assert_workbench_parser_error(self, ANCHOR_DOC, "anchors and aliases are unsupported")


class TestProvenanceLint(unittest.TestCase):
    def check(self, fm):
        errors: list[str] = []
        warnings: list[str] = []
        _check_provenance("concept.md", fm, errors, warnings)
        return errors, warnings

    def test_valid_provenance_family_is_accepted(self):
        fm, _ = parse_frontmatter(VALID_ATTESTED_DOC)
        errors, warnings = self.check(fm)

        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_date_only_last_modified_and_missing_usage_window_are_rejected(self):
        errors, _ = self.check(
            {
                "sources": [
                    {
                        "resource": "https://example.com/source",
                        "usage_count": 3,
                        "last_modified": "2026-05-30",
                    }
                ]
            }
        )

        self.assertTrue(any("last_modified" in error for error in errors))
        self.assertTrue(any("usage_window" in error for error in errors))

    def test_upstream_team_author_example_is_shape_valid(self):
        errors, _ = self.check(
            {
                "sources": [
                    {
                        "resource": "https://example.com/source",
                        "author": "team:ga4-docs",
                    }
                ]
            }
        )

        self.assertEqual(errors, [])

    def test_duplicate_source_ids_are_rejected(self):
        errors, _ = self.check(
            {
                "sources": [
                    {"id": "same", "resource": "https://example.com/a"},
                    {"id": "same", "resource": "https://example.com/b"},
                ]
            }
        )

        self.assertTrue(any("duplicate sources id" in error for error in errors))

    def test_reversed_usage_window_is_rejected(self):
        errors, _ = self.check(
            {
                "usage_window": {
                    "from": "2026-06-30T00:00:00Z",
                    "to": "2026-06-01T00:00:00Z",
                },
                "sources": [{"resource": "https://example.com/source"}],
            }
        )

        self.assertTrue(any("from is after" in error for error in errors))


class TestAttestedComputationLint(unittest.TestCase):
    def check(self, fm, body):
        errors: list[str] = []
        warnings: list[str] = []
        _check_attested_computation("concept.md", fm, body, errors, warnings)
        return errors, warnings

    def test_valid_inline_attested_computation_is_accepted(self):
        fm, body = parse_frontmatter(VALID_ATTESTED_DOC)
        errors, warnings = self.check(fm, body)

        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_runtime_and_exactly_one_computation_are_required(self):
        errors, _ = self.check({"type": "Attested Computation"}, "# Notes\n")

        self.assertTrue(any("runtime" in error for error in errors))
        self.assertTrue(any("exactly one fenced block" in error for error in errors))

    def test_heading_inside_unrelated_code_fence_is_ignored(self):
        errors, _ = self.check(
            {
                "type": "Attested Computation",
                "runtime": "python",
                "executor": {"resource": "references/run.md"},
                "attester": {"resource": "references/check.py"},
            },
            "```markdown\n# Computation\n```\n\n# Computation\n\n```python\nprint(1)\n```\n",
        )

        self.assertEqual(errors, [])

    def test_computation_path_rejects_inline_fence(self):
        errors, _ = self.check(
            {
                "type": "Attested Computation",
                "runtime": "python",
                "computation": "references/computations/revenue.py",
                "executor": {"resource": "references/run.md"},
                "attester": {"resource": "references/check.py"},
            },
            "# Computation\n\n```python\nprint(1)\n```\n",
        )

        self.assertTrue(any("must be omitted" in error for error in errors))

    def test_parameter_and_receipt_shapes_are_checked(self):
        errors, _ = self.check(
            {
                "type": "Attested Computation",
                "runtime": "bigquery",
                "parameters": [{"name": "year", "type": "integer", "required": "yes"}],
                "computation": "references/computations/revenue.sql",
                "executor": {"resource": "references/run.md", "receipt": ["job_id", 42]},
                "attester": {"resource": "references/check.py"},
            },
            "",
        )

        self.assertTrue(any("parameters[0].required" in error for error in errors))
        self.assertTrue(any("executor.receipt" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
