#!/usr/bin/env python3
"""Unit tests for pre-edit-freeze.py hook."""
import io
import json
import os
import sys
from unittest import mock

import pytest

# Add hooks/ dir to path so _lib imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hooks"))


class TestDenyPreToolUse:
    """Tests for the deny_pretooluse helper (imported from _lib)."""

    def test_deny_emits_json_permission_denied(self):
        """deny_pretooluse should emit JSON with permissionDecision: deny."""
        from _lib import deny_pretooluse

        stdout = io.StringIO()
        with mock.patch("sys.stdout", stdout), mock.patch("sys.exit") as exit_mock:
            deny_pretooluse("test reason")
        output = stdout.getvalue()
        payload = json.loads(output)
        assert (
            payload.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"
        )
        assert "test reason" in str(payload)

    def test_deny_exits_with_code_0(self):
        """deny_pretooluse should call sys.exit(0) after emitting."""
        from _lib import deny_pretooluse

        exit_calls = []
        with mock.patch(
            "sys.exit", lambda code: exit_calls.append(code)
        ), mock.patch("sys.stdout", io.StringIO()):
            deny_pretooluse("reason")
        assert exit_calls == [0]


class TestReadInput:
    """Tests for the read_input helper (imported from _lib)."""

    def test_parses_valid_json(self):
        """read_input should parse valid Claude Code hook JSON from stdin."""
        from _lib import read_input

        stdin = io.StringIO('{"tool_input": {"file_path": "src/main.py"}}')
        with mock.patch("sys.stdin", stdin):
            result = read_input()
        assert result["tool_input"]["file_path"] == "src/main.py"

    def test_empty_stdin_returns_empty_dict(self):
        """read_input with empty stdin should return an empty dict."""
        from _lib import read_input

        with mock.patch("sys.stdin", io.StringIO("")):
            result = read_input()
        assert result == {}

    def test_malformed_json_returns_empty_dict(self):
        """read_input with invalid JSON should return empty dict, not raise."""
        from _lib import read_input

        with mock.patch("sys.stdin", io.StringIO("not valid json")):
            result = read_input()
        assert result == {}


class TestEmit:
    """Tests for the emit helper (imported from _lib)."""

    def test_emit_prints_json_to_stdout(self):
        """emit should print a JSON-encoded dict to stdout."""
        from _lib import emit

        stdout = io.StringIO()
        with mock.patch("sys.stdout", stdout):
            emit({"foo": "bar"})
        output = stdout.getvalue()
        assert json.loads(output) == {"foo": "bar"}


class TestWarnToStderr:
    """Tests for warn_to_stderr (imported from _lib)."""

    def test_warn_to_stderr_writes_to_stderr(self):
        """warn_to_stderr should write to stderr."""
        from _lib import warn_to_stderr

        stderr = io.StringIO()
        with mock.patch("sys.stderr", stderr):
            warn_to_stderr("warning message")
        assert "warning message" in stderr.getvalue()