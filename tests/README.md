# Test Coverage — molecule-freeze-scope

## What We Test

This plugin has **executable hooks** (Python), so it warrants real unit + integration tests, not just smoke tests.

| File | What | How |
|------|------|-----|
| `hooks/_lib.py` | `deny_pretooluse`, `read_input`, `emit`, `warn_to_stderr` helpers | pytest unit tests (mocked I/O) |
| `hooks/pre-edit-freeze.py` | Freeze path resolution + deny/pass logic | pytest integration tests (subprocess with `FREEZE_PATH` env var) |

## Key Design Decisions

### `FREEZE_PATH` env var

The hook accepts a `FREEZE_PATH` environment variable to control the freeze file
location. This decouples tests from `__file__`-relative path logic, which behaves
differently depending on whether the Python interpreter resolves `__file__` as
relative or absolute (which varies by how the script is invoked).

### Path resolution in `_lib.get_repo_root`

When `__file__` is absolute (e.g. `/tmp/molecule-ai-plugin-.../hooks/hook.py`),
a naive `dirname(dirname(dirname(__file__)))` chain overshoots by one level.
`get_repo_root` detects this by checking whether the resolved parent contains a
`hooks/` subdirectory and adjusts accordingly.

## Running Tests

```bash
python -m pytest tests/ -v
```
