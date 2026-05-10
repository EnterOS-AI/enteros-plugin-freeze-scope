#!/usr/bin/env python3
"""Integration tests for pre-edit-freeze.py hook logic.

Tests run the hook as a subprocess so the full environment (stdin/stdout,
path resolution) matches production.  The FREEZE_PATH env var controls where
the hook looks for the freeze file, letting tests use a temp location
without depending on __file__-relative path logic.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
HOOK_PATH = REPO_ROOT / "hooks" / "pre-edit-freeze.py"


class TestPreEditFreezeMainLogic(unittest.TestCase):
    """Integration tests using FREEZE_PATH to isolate the freeze location."""

    def _run_with_freeze(self, freeze_content, tool_input):
        """Write freeze_content to a temp file and run the hook with FREEZE_PATH."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".freeze", delete=False
        ) as f:
            f.write(freeze_content)
            freeze_path = f.name

        try:
            result = subprocess.run(
                [sys.executable, str(HOOK_PATH)],
                input=json.dumps({"tool_input": tool_input}),
                capture_output=True,
                text=True,
                env={**os.environ, "FREEZE_PATH": freeze_path},
            )
            return result.stdout, result.stderr
        finally:
            Path(freeze_path).unlink(missing_ok=True)

    def test_allows_matching_path(self):
        """Edit within freeze scope should pass (no denial output)."""
        output, err = self._run_with_freeze("src/", {"file_path": "src/main.py"})
        assert "permissionDecision" not in output
        assert "deny" not in output.lower()

    def test_blocks_non_matching_path(self):
        """Edit outside freeze scope should be denied."""
        output, err = self._run_with_freeze("src/", {"file_path": "docs/config.md"})
        payload = json.loads(output)
        assert (
            payload.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"
        ), f"Expected deny, got: {output!r}"

    def test_always_allows_claude_dir(self):
        """.claude/ writes should always pass even when freeze is active."""
        output, err = self._run_with_freeze("src/", {"file_path": ".claude/freeze"})
        assert "deny" not in output.lower()

    def test_empty_freeze_file_allows_all(self):
        """Empty .claude/freeze should allow all edits."""
        output, err = self._run_with_freeze("", {"file_path": "any/path.go"})
        assert "deny" not in output.lower()

    def test_notebook_edit_blocked_outside_scope(self):
        """NotebookEdit outside scope should also be blocked."""
        output, err = self._run_with_freeze(
            "notebooks/", {"notebook_path": "src/analysis.py"}
        )
        payload = json.loads(output)
        assert (
            payload.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"
        ), f"Expected deny, got: {output!r}"


if __name__ == "__main__":
    unittest.main(verbosity=2)
