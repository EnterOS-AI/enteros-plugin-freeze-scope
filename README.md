# molecule-freeze-scope

Lock file edits to a single path glob. Prevents the agent from modifying files outside a configured scope — useful when delegating risky work or restricting access to sensitive directories.

## How it works

The plugin watches for `Edit` / `Write` / `NotebookEdit` calls. If the target path does not contain the glob pattern in `.claude/freeze`, the call is denied with a reason visible to the user.

`.claude/freeze` is a plain-text file containing a single path pattern:

```
src/
```

Any edit/write touching a path not containing `src/` is blocked. Edits to `.claude/` itself are always allowed (so the freeze can be removed).

## Install

### In org template (org.yaml)

```yaml
plugins:
  - molecule-freeze-scope
```

### From URL (community install)

```
github://Molecule-AI/molecule-ai-plugin-molecule-freeze-scope
```

## Usage

1. Activate the plugin in a workspace
2. Create `.claude/freeze` with the allowed path pattern:

   ```bash
   echo "src/" > .claude/freeze
   ```

3. Attempted edits outside `src/` are blocked:

   ```
   freeze: edit to docs/config.md refused — scope locked to 'src/'.
   Remove .claude/freeze to unlock.
   ```

4. Remove the freeze:

   ```bash
   rm .claude/freeze
   ```

## Hooks

- **PreToolUse:Edit** — blocks writes outside the freeze scope
- **PreToolUse:Write** — same
- **PreToolUse:NotebookEdit** — same

## Architecture

```
hooks/
  pre-edit-freeze.py   # Python hook — reads .claude/freeze, denies mismatches
  pre-edit-freeze.sh   # Shell wrapper (called via settings-fragment.json)
  _lib.py              # Shared helpers: read_input, deny_pretooluse, warn_to_stderr
adapters/
  claude_code.py       # Registers hooks via plugins_registry.builtins
settings-fragment.json # Declares PreToolUse hook binding for Edit|Write|NotebookEdit
```

## Runtime

- `claude_code` — primary

## Known issues

See [known-issues.md](known-issues.md).

## License

Business Source License 1.1 — © Molecule AI.
