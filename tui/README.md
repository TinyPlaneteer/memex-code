# memex-tui

Memex Code's terminal UI, shaped after Claude Code's: `memex` with no arguments opens it.
It is a front end like any other: it runs on Memex Code's `AppAPI` (`memex_code/host/app.py`), a
`LocalApp` in process or a `RemoteApp` against `memex serve` (`memex --server URL`), and
imports no plugin.

## Install

```bash
uv tool install 'memex-code[tui]'     # or: pip install 'memex-code[tui]'
# from a checkout of the repository:  uv tool install '.[tui]'
```

It is released with `memex`, always at the same version, and the `tui` extra pins it. `memex` finds it through the
entry-point group `memex_code.frontends` (name `tui`) and prints the install line when it is
missing. Documentation: <https://github.com/TinyPlaneteer/memex-code/tree/main/docs/guides/terminal>.

## Develop

It is a member of the repository's uv workspace. From the repository root:

```bash
make tui        # its lint, types and tests (also part of make check)
```

`screenshots/` holds what it looks like next to Claude Code ([screenshots/README.md](https://github.com/TinyPlaneteer/memex-code/blob/main/tui/screenshots/README.md)).
