# ADR-004: Memex Code reads only its own configuration places, in Claude Code's formats

- Status: accepted
- Date: 2026-10-28

## Context

Memex Code supports Claude Code's configuration mechanisms (instruction layering, settings, hooks,
skills, agent files, MCP servers, plugin directories). The question is whose files it reads.
Reading `~/.claude/` and a project's `.claude/` would make Memex Code zero-setup for Claude Code
users, and would also run Claude Code's hooks, servers and permissions under a different
program, with the two tools changing each other's behavior.

## Decision

Memex Code reads only `~/.memex/` (`MEMEX_HOME`), a project's `.memex/` (most of it only after
`memex trust`), `MEMEX.md` and the cross-tool `AGENTS.md`, and the machine's managed directory
(`/etc/memex`). The mechanisms and file formats inside are Claude Code's. Claude Code's own
places (`~/.claude/`, `.claude/`, `CLAUDE.md`, `.mcp.json`, `CLAUDE_*` variables) are never
read (`memex_code/cli/settings_files.py`, `memex_code/plugins/instructions/files.py`). A trusted
project's MCP servers start only with Claude Code's consent keys in its own settings.

## Rationale

Two programs sharing one configuration directory means a hook or MCP server written for one
silently runs in the other, with different permission semantics; a user cannot reason about
either. Same formats, separate places keeps migration a copy, not a rewrite, and keeps each
tool's behavior its own. Gating project configuration on trust means a cloned repository
cannot configure the agent or start a process by itself.

Rejected: reading Claude Code's places directly or as a fallback (cross-tool side effects);
memex-specific formats (users rewrite everything, and the models' priors on those files are
lost).

## Consequences

- Users copy or symlink what they want to share; texts the model sees name `MEMEX.md` and
  `.memex/` where they mean Memex Code's files (a listed parity deviation).
- Claude Code's environment knobs exist under the `MEMEX_` prefix.
