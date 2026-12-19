# Configuration

Where Memex Code's settings come from, which one wins, and what a project may change only once
you trust it. Every key and variable is listed in [Configuration keys](../reference/config.md).

## Two kinds of settings

Memex Code has two configuration surfaces, and they answer different questions:

- **Memex Code's own: which model, which provider, which store, which plugins.** These come from
  command-line flags, `MEMEX_*` environment variables and `~/.memex/config.toml`
  (`memex_code/cli/config.py`).
- **Claude Code's formats: what the agent may do and how it behaves.** Permission rules,
  hooks, MCP servers, sandbox, `env`, language, attribution lines, the starting agent. These
  come from settings files in Claude Code's `settings.json` format, read from Memex Code's own
  places (`memex_code/cli/settings_files.py`). Agent files, skills, commands, instruction files and
  plugin folders are Claude Code's formats too.

<Diagram name="start-config-places" caption="Higher wins. The two project settings files load only after memex trust." />

## Model, provider, store: flags > environment > `config.toml`

For the model, the provider, the base URL, the API key, the store and the effort, the first
of these that sets a value wins (`load_settings` in `memex_code/cli/config.py`):

1. a flag: `--model`, `--provider`, `--base-url`, `--store`, `--effort`;
2. an environment variable: `MEMEX_MODEL`, `MEMEX_PROVIDER`, `MEMEX_BASE_URL`, `MEMEX_API_KEY`,
   `MEMEX_STORE`, `MEMEX_EFFORT`, `MEMEX_MODELS_FILE`;
3. for the model and the effort only: the settings files' `model`, and their
   `modelSettings.<model>.effortLevel` or `effortLevel`, where the terminal UI's `/model` and
   `/effort` save ([effort and thinking](../guides/models.md#effort-and-thinking));
4. a key in `~/.memex/config.toml`: `model`, `provider`, `base_url`, `api_key`, `store`,
   `effort`, `models_file`.

With no API key set, the `anthropic` provider also reads `ANTHROPIC_API_KEY` and
`openai_compat` reads `OPENAI_API_KEY`; `openai_responses` reads no variable of its own. A
missing key stops the start with a message naming
where to set one. The store defaults to `sqlite:///~/.memex/tasks.db`.

A complete `config.toml` might look like this:

```toml
# ~/.memex/config.toml
model = "claude-sonnet-5-5"
provider = "anthropic"            # or openai_compat, openai_responses, or a table's name
effort = "high"
# store = "postgres://memex:…@db.internal/memex"

[providers.deepseek]              # more providers; each model goes to the one that serves it
family = "openai_compat"
base_url = "https://api.deepseek.com/v1"
api_key = "{env:DEEPSEEK_API_KEY}"
models = ["deepseek-flash", "deepseek-v4-pro"]

[plugins.shell]                   # a plugin's arguments, by its name
background = true
[plugins.web]
enabled = false                   # switched off for every agent

[agents.main]
add_plugins = ["my_plugin"]       # plugins added to an agent without copying its file
```

How a model id finds its provider, and how a task records that choice so every worker sends
it the same way, is in [Models and providers](../guides/models.md) and
[Providers and model routing](../how-it-works/models.md). Plugin tables are covered under
[Plugin settings](../reference/config.md#plugin-settings).

`config.toml` exists only in `~/.memex/`. A project has no `config.toml`; what a project may
set goes in its settings files.

## Settings files (Claude Code's format)

Settings files are JSON objects in Claude Code's `settings.json` format. Memex Code reads them in
this order, each later one winning a key the earlier ones set:

| # | File | Whose | Read |
|---|---|---|---|
| 1 | `~/.memex/settings.json` | yours | always |
| 2 | `<project>/.memex/settings.json` | the project's, checked in | once the project is trusted |
| 3 | `<project>/.memex/settings.local.json` | the project's, kept out of git | once the project is trusted |
| 4 | the `--settings` file or JSON string | yours, for one `memex -p` run | when given |
| 5 | `managed-settings.json` in the machine's directory | the machine's administrator | always |

The machine's directory is `/etc/memex` on Linux, `/Library/Application Support/Memex Code` on
macOS and `C:\Program Files\Memex Code` on Windows. `--setting-sources user,project,local` (a
`memex -p` flag) picks which of 1–3 are read; the managed file is always read.

How the files combine:

- A plain key a later file sets wins: `model`, `agent` (the agent front ends start with),
  `outputStyle`, `language`, each `attribution` line, each `env` variable,
  `permissions.defaultMode`.
- Permission rule lists (`permissions.allow`, `deny`, `ask`) and
  `permissions.additionalDirectories` add up across files, without repeats.
- `permissions.disableBypassPermissionsMode: "disable"` in any file switches bypass mode off;
  no file switches it back on.
- `sandbox` merges list by list, but a project's files may only tighten it: they cannot turn
  it off, open more paths, hosts or commands, or set `bwrapPath` (which only the managed file
  sets).
- Hooks and MCP consent (`enabledMcpjsonServers`, `disabledMcpjsonServers`,
  `enableAllProjectMcpServers`) are read from the same file list by the hooks and MCP plugins.

**`env` comes first.** The merged `env` object is set into Memex Code's process before anything
else is read, as Claude Code does: a `"env": {"MEMEX_MODEL": "…"}` in a settings file acts like
that environment variable, and every command, hook and MCP server Memex Code starts sees it.

What each settings key does is in the guides: permissions and hooks in
[Permissions and hooks](../guides/permissions.md), MCP servers in [MCP servers](../guides/mcp.md),
the sandbox in [Where commands run](../guides/sandbox.md). The keys Memex Code reads are listed in
[Configuration keys](../reference/config.md#settings-files).

## Trust

A cloned repository must not be able to change what your agent may do, or start a process,
by itself. So a project's own configuration loads only after you trust it:

```bash
cd ~/code/some-project
memex trust
```

or answer "Yes, I trust this folder" when the terminal UI asks on first opening a folder ("No,
exit" quits). The trusted folders are kept in `~/.memex/trusted.json` (`memex_code/cli/trust.py`); the check is on
the exact folder Memex Code starts in.

| In a project | Before trust | After trust |
|---|---|---|
| `.memex/settings.json`, `.memex/settings.local.json` | not read | read |
| `.memex/plugins/` (Python plugin files, Claude Code plugin folders) | not loaded, with a notice | loaded |
| `.memex/agents/` | not loaded, with a notice | loaded |
| `.memex/skills/`, `.agents/skills/` | not loaded, with a notice | loaded |
| `.memex/commands/` | not loaded | loaded |
| `.memex/prompts/` (prompt overrides) | not read, with a notice | read |
| `.memex/mcp.json` | servers never start | a server starts only with consent in the project's own settings files: `enableAllProjectMcpServers: true` or its name in `enabledMcpjsonServers` |
| `MEMEX.md`, `.memex/MEMEX.md`, `MEMEX.local.md`, `.memex/rules/`, `AGENTS.md` | read | read |

Instruction files are read either way, as Claude Code reads `CLAUDE.md`: they are text for the
model, not settings. Consent for a project's MCP servers given in your own
`~/.memex/settings.json` does not count, so a repository that reuses a server's name cannot
start it through your consent.

The settings files and plugin folders are read for the folder a front end or server starts in.
Trusting a folder at the terminal UI's question loads its plugins, agents, skills and prompts at
once, and reads the settings files again, so the project's `.memex/settings*.json` apply from
the next turn without a restart: permission rules, hooks, MCP servers (and the consent for its
`.memex/mcp.json`), skills, plan mode, language. `/reload-plugins` reads them again the same way
after you edit one. What is read only at the start (`env`, `model`, `agent`, `sandbox`) is not
reapplied: when it changed, the UI says to restart Memex Code, and says so at every new task until
you do. Prompt overrides, skills and the permission checks look at each task's own working
directory, so on a server a task running in an untrusted directory does not get that
directory's prompts or skills.

## Instructions: `MEMEX.md` and `AGENTS.md`

Project instructions work like Claude Code's `CLAUDE.md`, under Memex Code's names
(`memex_code/plugins/instructions/files.py`):

| File | Kind |
|---|---|
| `MEMEX.md` and `.memex/rules/` in the machine's directory | the administrator's |
| `~/.memex/MEMEX.md` and `~/.memex/rules/` | yours, every project |
| `MEMEX.md` or `.memex/MEMEX.md` in each folder from the outermost parent down to the working directory | the project's |
| `AGENTS.md`, in a folder that has neither of the above | the cross-tool file |
| `MEMEX.local.md` | yours for this project, kept out of git |
| `.memex/rules/*.md` | rules, optionally limited to `paths:` globs in their frontmatter |

`@path` mentions import another file; imports nest at most four deep (the file that starts
the chain is depth 0, and a file at depth 5 is not read). An import from a project file
must stay inside the working directory or the folder of the file that started the chain.
`/init` writes a `MEMEX.md` for the project. More in
[Instructions and memory](../guides/memory-and-instructions.md).

## Where else Memex Code looks

Everything under `~/.memex` is Memex Code's home; set `MEMEX_HOME` to move it.

| Path | Holds |
|---|---|
| `~/.memex/config.toml` | model, provider, store, plugin tables |
| `~/.memex/settings.json` | your settings (Claude Code's format); also `pluginConfigs` for Claude Code plugins |
| `~/.memex/tasks.db` | the default sqlite store: every task's log |
| `~/.memex/trusted.json` | trusted projects |
| `~/.memex/agents/`, `<project>/.memex/agents/` | agent files; a later file wins a name |
| `~/.memex/skills/`, `~/.agents/skills/`, `<project>/.memex/skills/`, `<project>/.agents/skills/` | skills (`~/.agents/skills` is under your home directory whatever `$MEMEX_HOME` says); the project's are read in the working directory and each folder above it up to the repository's root |
| `~/.memex/commands/`, `<project>/.memex/commands/` | typed slash commands (Claude Code's `commands/*.md`) |
| `~/.memex/prompts/`, `<project>/.memex/prompts/` | prompt overrides, by prompt name |
| `~/.memex/plugins/`, `<project>/.memex/plugins/` | plugin files and Claude Code plugin folders |
| `~/.memex/plugin-sources.json` | where each `memex plugin add` install came from |
| `~/.memex/plugin-data/<name>/` | a Claude Code plugin's `${CLAUDE_PLUGIN_DATA}` |
| `~/.memex/mcp-auth/` | MCP sign-ins and OAuth client secrets (owner-only) |
| `~/.memex/server-token` | `memex serve`'s bearer token (owner-only), read by clients on the same machine |
| `~/.memex/scratch/<date>/<id>/` | the directories of tasks created without one through `memex serve` |
| `~/.memex/logs/serve.log` | `memex service`'s output on macOS |
| `~/.memex/cache/models/` | providers' model listings, kept a day |
| `~/.memex/tool-results/<task>/` | tool outputs too long to return inline |
| `~/.memex/image-cache/<task>/` | images pasted into a prompt |
| `~/.memex/plans/`, `~/.memex/projects/<project>/memory/`, `~/.memex/agent-memory/` | plan files and auto memory |
| `~/.memex/device_id` | the random device id Claude Code also sends in `metadata.user_id` |

Several hosts must see the same `~/.memex` (copied, or `MEMEX_HOME` on shared storage) for the
same plugins and agents; which parts must be shared is in
[Run it as a server](../guides/server.md).

Memex Code never reads `~/.claude/`, `.claude/`, `CLAUDE.md`, `.mcp.json` or `CLAUDE_*` variables
([ADR-004](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/adr/004-noeta-reads-only-its-own-config-places.md)).
To reuse Claude Code files, copy or link them into Memex Code's places; the formats are the same.

## Secrets: `{env:…}` and `{keyring:…}`

Plugin arguments, channel arguments, provider tables and agent files' plugin settings may hold
a secret as a reference instead of the value:

```toml
[providers.claude]
family = "anthropic"
api_key = "{env:ANTHROPIC_API_KEY}"

[channels.chat_bridge]
token = "{keyring:chat-bridge/bot}"     # needs the keyring extra
```

- `{env:NAME}` is replaced by that environment variable when the plugin is made; an unset
  variable is an error naming where it was used.
- `{keyring:service/user}` is read from the operating system's keyring; it needs the `keyring`
  extra.
- Only the reference is stored in config files and in task logs.
- A variable a reference names becomes Memex Code's own credential: commands, hooks and MCP servers
  Memex Code starts do not inherit it. `MEMEX_API_KEY`, `MEMEX_STORE`, `MEMEX_SERVER_TOKEN`,
  `MEMEX_MCP_CLIENT_SECRET` and `MEMEX_WEB_SEARCH_API_KEY` are always withheld the same way
  (`memex_code/toolkit/local_env.py`).

The same references work in the top-level `api_key` and `extra_headers` of `config.toml`, so the
default provider's key need not be written in the file either.

## The machine's say: `[policy]`

An administrator can allow and block plugins by name over every other setting, in the managed
directory's `config.toml` (`memex_code/cli/plugin_policy.py`):

```toml
# /etc/memex_code/config.toml
[policy]
allowed_plugins = ["my_company_plugin"]   # when set, only these third-party plugins load
blocked_plugins = ["web"]                 # never load, built-in or not
```

`allowed_plugins` never blocks the plugins Memex Code ships; `blocked_plugins` blocks anything. A
plugin file is checked by its file name before it is imported, every plugin, channel and
Claude Code plugin by its name.
