# memex-hello

An example Memex Code plugin, packaged on its own: a `Greet` tool, state folded from the task log,
a question to the person (`Greet` with no name), a reminder with a notice for the person, a
`/greet` slash command, and a status item front ends show (`ui`). See `src/memex_hello/__init__.py`.

The entry point in `pyproject.toml` is what makes it a plugin:

```toml
[project.entry-points."memex_code.plugins"]
hello = "memex_hello:Hello"
```

Once installed next to Memex Code, name it in an agent file:

```yaml
plugins:
  - hello: {greeting: Hi}
```

or add it to the main agent from `~/.memex/config.toml`:

```toml
[plugins.hello]
greeting = "Hi"

[agents.main]
add_plugins = ["hello"]
```

Without packaging, copy `src/memex_hello/` to `~/.memex/plugins/hello/` (or a trusted
project's `.memex/plugins/`), or try it for one run with
`memex --plugin-dir src/memex_hello`. `Hello` sets no `add_to`, so either way it joins an
agent only through the `add_plugins` line above (Memex Code says so when it joins none);
`memex plugins` shows where each plugin comes from.

`make example` at the repository root installs it in a throwaway environment and runs
`tests/`.
