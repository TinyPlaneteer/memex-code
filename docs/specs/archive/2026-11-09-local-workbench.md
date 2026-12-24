---
status: done
created: 2026-11-09
branch: feat/local-workbench-2026-11-09
---

# Local workbench: one-command web app, self-update, quiet errors

## Goal

A user who ran `uv tool install 'memex[tui,server]'` gets, with no build step:

- `memex web` — the web app opens in the browser against a background local server; `memex web stop` / `memex web status`.
- A web and desktop UI shaped like a local workbench (Codex's desktop app): a left column of projects (folders), each with its sessions; add a project, start a session in it.
- `memex update` — upgrades memex in place, keeping the extras it was installed with.
- An unexpected error prints one line and where the full report went, not a Python traceback.
- Desktop installers attached to each GitHub Release.

## Non-goals

- Signing / notarizing the desktop installers (unsigned; maintainer's call later).
- Git worktrees, branch pickers, cloud environments, a terminal pane or a file tree in the web app.
- Auto-update inside the desktop app; update notifications in the TUI.
- Changing `memex serve`'s deployment behavior or its defaults beyond serving the bundled web app.

## Context

- `memex serve` (`memex/cli/main.py`, `memex/host/http.py`) serves the HTTP API and, with `--web DIR`, static files. The web app (`web/`) is built from source only; the wheel ships no web files.
- The web app was aligned with Claude Code's web app: a session list grouped by directory, no project concept. Desktop (`desktop/`) picks a folder only via File > Open Project Folder and restarts its server with `--allow-root` for folders outside home.
- `main()` catches `ConfigError`, `AgentFileError`, `PluginArgumentError` and missing extras; anything else prints a traceback.
- uv tool installs record their requirement (extras, pin) in `<tool dir>/uv-receipt.toml`; `--reinstall` keeps only the extras it names.

## Decisions

- `memex serve` stays the deployment command (foreground, any bind, operator flags). `memex web` is the local convenience over the same server: loopback only, background, its own token, opens the browser; a second `memex web` reuses the running server.
- `memex web` starts `memex serve --host 127.0.0.1 --port <8642, else a free port> --allow-root <home>` with the bundled web app. Its state (pid, port, token, log path) is one file under `~/.memex/` with mode 0600; the token is passed via `MEMEX_SERVER_TOKEN` in the child's environment, never argv. Stale state (dead pid) is cleaned up silently.
- The wheel carries the built web app inside the `memex` package; `memex serve` serves it when `--web` is not given and the files are present. A wheel built without node still works (API only) and `memex web` then says the web files are missing.
- Projects are server-side: `GET /projects` → the saved list plus the distinct directories of existing (unarchived) sessions, each `{path, name, saved, sessions}`; `POST /projects {path}` saves one (must pass the same check as a new task's `cwd`; 403 otherwise); `DELETE /projects {path}` unsaves it (sessions stay). Saved list persisted next to the store (`~/.memex/projects.json` by default). `GET /dirs?path=` lists subdirectories of an allowed directory, for the web app's folder picker.
- Desktop keeps its native folder picker and `--allow-root` restart, then registers the folder via `POST /projects`.
- `memex update`: uv tool install → `uv tool install --reinstall` with the receipt's extras and `--with`, the version pin dropped; pip install → `pip install -U 'memex[<installed extras>]'`; a source/editable install → print the commands, change nothing. Says "already up to date" when PyPI's latest equals the installed version. A running `memex web` server is stopped first and restarted after.
- Unexpected exceptions in `main()`: one line `memex: unexpected error: <type>: <message>` plus the path of a crash report (traceback, version, argv) under `~/.memex/logs/`; `-v` / `MEMEX_DEBUG=1` prints the traceback too. `KeyboardInterrupt` exits 130 quietly.
- Desktop installers (macOS dmg, Linux AppImage + deb), unsigned, built in the release workflow and attached to the GitHub Release.

## Plan

- [x] Python: crash fallback in `main()` + crash report
- [x] Python: `/projects` and `/dirs` endpoints (+ OpenAPI, `RemoteClient`/`AppAPI` only if the TUI needs them — it does not)
- [x] Python: bundled web app in the wheel; `make build` and release `build` job build `web/` first; smoke step asserts the wheel has `index.html`
- [x] Python: `memex web`, `memex web stop`, `memex web status`
- [x] Python: `memex update`
- [x] Web: workbench layout — projects column with sessions, add project (folder picker over `/dirs`, desktop native picker), new session in the selected project
- [x] Desktop: register chosen folders via `/projects`; open on the last project
- [x] Release: desktop installers job attached to the GitHub Release
- [x] Docs (en + zh): front-ends, quickstart install/upgrade, CLI reference, troubleshooting; CHANGELOG Unreleased

## Acceptance criteria

- Fresh venv + built wheel: `memex web --no-open` prints a URL that serves the app and the API answers with the printed token; `memex web status` shows it; `memex web stop` stops it; a second `memex web` reuses the first server.
- `memex update` in a uv tool install with `[tui,server]` reinstalls with both extras (verified by a test against a fake receipt and a recorded command line).
- A forced unexpected exception prints no traceback without `-v`, and the crash report file exists.
- The web app shows projects with their sessions, can add a project and start a session in it (vitest + Playwright).
- `make check` green; `make frontends` green.

## Risks

- Wheel size grows by the web build (~0.7 MB).
- Release now needs node in the build job; a node failure blocks the Python release.
- `--allow-root <home>` for `memex web` lets the local web app start tasks anywhere under home — same as desktop today.

## Progress log

- 2026-11-09 owner: Codex-style local workbench; do all five proposals.
- 2026-11-09 crash fallback: `-v` is already `--version` (Claude Code's flag), so the traceback switch is `--verbose` (anywhere on the command line) or `MEMEX_DEBUG=1`. The TUI hands an error that ended it back to `main()` (Textual's own traceback, with every frame's locals, is no longer printed); `-p` goes through `main()` already.
- 2026-11-09 `/projects` and `/dirs` (`memex/host/projects.py`, `_http_routes.py`), as decided, plus these details the web app can rely on: `path` is the directory's real path (symlinks resolved; sessions are counted by their cwd's real path); the list is the saved projects in the order saved, then the other session directories, most recently used first; the count covers the 500 most recent root tasks; `POST /projects` answers 200 with the project (400 when the path is not a directory), `DELETE /projects` answers `{ok: true}`; `GET /dirs` without `path` lists the server's own directory, a relative `path` is taken from it, and `parent` is `null` when the parent is outside the allowed directories. The saved list is `projects.json` beside a sqlite store's file, else in memex's home.
- 2026-11-09 bundled web app: `make web-bundle` builds `web/` and copies `web/dist` to `memex/host/web_dist/` (ignored by git, a hatch `artifacts` entry so both the sdist and the wheel built from it carry it; wheel 1.36 MB). `make build` and the release `build` job run it first; the job fails when the wheel lacks `memex/host/web_dist/index.html`. `memex serve` without `--web` serves it when present (`memex.host.http.bundled_web_dir`).
- 2026-11-09 `memex web` (`memex/cli/web_command.py`): the server runs in the directory `memex web` was started in (so that one is allowed too, and is where `/dirs` starts), besides `--allow-root <home>`; it is `python -m memex.cli.main serve … --web <bundled dir>` with the global `--model/--provider/--base-url/--store/--effort` passed on; state `~/.memex/web.json`, log `~/.memex/logs/web.log` (rewritten per start). `stop` signals only a pid that answers the token or whose command line is `memex.cli.main serve` (a reused pid is left alone), SIGTERM to its process group, SIGKILL after 10 s. `status` exits 1 when not running. A new server needs a model, checked before it starts.
- 2026-11-09 `memex update` (`memex/cli/update_command.py`): the uv command also keeps the receipt's `python` and index options (`--default-index` / `--index`: a mirror lagging PyPI would otherwise reinstall the old version); verified that `uv tool install --reinstall NAME` without a pin moves a pinned tool to the latest. An environment without pip (made by uv) is upgraded with `uv pip install --python <it>`. "Already up to date" when PyPI's version is not newer (numeric compare: a checkout ahead of PyPI is not downgraded). A source/editable install (PEP 610 `direct_url.json`) prints the commands without asking PyPI. After the update it reports the version a new process prints.
- 2026-11-09 docs (Python half): CLI reference (`memex web`, `memex update`, errors, `serve --web` default), quickstart (upgrade, the web app), troubleshooting, HTTP API reference (projects and directories), a short `memex web` paragraph in front-ends, CHANGELOG Unreleased; en + zh. The rest of front-ends (its "built from source, not published" note now out of date) is the front-end side's.
- 2026-11-09 merged py + ui branches; CHANGELOG combined, front-ends docs from ui.
