# Quickstart

Five minutes from nothing to a working agent: install Memex Code, point it at a model, use the
terminal UI and `memex -p`, then come back to a conversation later.

## 1. Install

You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). Install `memex` with its
terminal UI from PyPI:

```bash
uv tool install 'memex-code[tui]'      # or: pip install 'memex-code[tui]'
```

From a checkout instead:

```bash
git clone https://github.com/TinyPlaneteer/memex-code && cd memex
uv tool install '.[tui]'
```

Check it: `memex --version`.

The terminal UI is its own package, `memex-tui` (in `tui/`), released with Memex Code at the same
version; the `tui` extra pins it. Without it `memex` still runs `-p`, `serve`, `worker` and
`acp`, and tells you how to add the UI when you start it bare.
Optional extras add the rest:

| Extra | For |
|---|---|
| `tui` | the terminal UI (`memex-tui`) |
| `server` | `memex serve`, the HTTP / WebSocket API |
| `acp` | `memex acp`, the Agent Client Protocol for Zed and other editors |
| `postgres` | a Postgres store, for many workers |
| `keyring` | `{keyring:service/user}` secrets in config |
| `workflow` | the `Workflow` tool's script engine (`mini-racer`, an embedded V8 of about 80 MB) |

Several at once: `uv tool install 'memex-code[tui,acp,server,postgres]'`.
A `uv tool install --reinstall` keeps only the extras and `--with` packages it names, so name
all of them each time. When a command needs an extra you do not have, Memex Code says which one
and prints the install line.

**Upgrade** with `memex update`: it checks PyPI and reinstalls the latest release with the
extras and `--with` packages you installed it with (a pip install gets `pip install -U`; a
checkout is left to you). It says `memex is up to date` when there is nothing newer.

## 2. Pick a model and a provider

Memex Code needs a model id and a way to reach it. The quickest is environment variables.

**Anthropic's API:**

```bash
export MEMEX_MODEL=claude-sonnet-5-5
export MEMEX_API_KEY=sk-ant-...          # or ANTHROPIC_API_KEY
```

**An OpenAI-compatible endpoint** (vLLM, a gateway, DeepSeek, …): name the provider and the
base URL too.

```bash
export MEMEX_PROVIDER=openai_compat
export MEMEX_BASE_URL=https://llm.example.com/v1
export MEMEX_MODEL=deepseek-flash
export MEMEX_API_KEY=...                 # or OPENAI_API_KEY
```

The base URL is different per provider family:

| `MEMEX_PROVIDER` | `MEMEX_BASE_URL` | Memex Code sends to |
|---|---|---|
| `anthropic` (the default) | the host only, e.g. `https://api.anthropic.com` | `<base>/v1/messages` |
| `openai_compat` | ending in `/v1` | `<base>/chat/completions` |
| `openai_responses` | the whole `…/v1/responses` URL | that URL |

The same settings work as flags (`--model`, `--provider`, `--base-url`) or as keys in
`~/.memex/config.toml`, which is the better home once you settle on them:

```toml
# ~/.memex/config.toml
model = "claude-sonnet-5-5"
provider = "anthropic"
# the key: MEMEX_API_KEY or ANTHROPIC_API_KEY in the environment,
# or api_key here: a literal "sk-ant-..." or a reference such as "{env:MY_KEY}"
```

Flags win over environment variables, which win over `config.toml`
([Configuration](./configuration.md)). Several providers at once, models the catalog does not
know, and the aliases `opus`, `sonnet`, `haiku` are covered in
[Models and providers](../guides/models.md).

A model the catalog does not know still runs, with a conservative 128,000-token window and a
16,384-token output cap, and Memex Code says so at start. Give it its real limits in a
`[providers.<name>]` table or a models file ([Configuration keys](../reference/config.md)).

## 3. First run in the terminal UI

```bash
cd ~/code/some-project
memex
```

The first time you open a folder, Memex Code asks whether you trust it. Saying yes runs
`memex trust` for that folder: from then on its own `.memex/` settings, agents, skills,
prompts and plugins load. Saying no exits. (You can also run `memex trust` yourself before
starting.)

Then type what you want, as you would in Claude Code:

```text
> what does this repository do, and how are its tests run?
```

A few things to know on the first day:

- **Permission mode.** New tasks start in `bypassPermissions`: nothing asks but deny and ask rules
  and protected paths. Shift+Tab cycles the modes (`default` asks before changes, `acceptEdits`,
  `plan`, `auto`, `bypassPermissions`); `--permission-mode` picks the starting one. Approvals show
  as cards you answer in place
  ([Permissions and hooks](../guides/permissions.md)).
- **Slash commands.** `/help` lists them; `/model`, `/effort`, `/context`, `/cost`, `/compact`,
  `/rewind`, `/resume` and the rest are in [The Memex Code command](../reference/cli.md#slash-commands).
- **Stop and leave.** Esc stops the current turn; `/exit` quits. The task stays in the store.

Everything Memex Code keeps lives under `~/.memex/` (or `$MEMEX_HOME`): the store
`~/.memex/tasks.db`, settings, trusted folders, plugins. Memex Code creates that folder readable by
you only and warns if it, or the store file, is open to other users.

## 4. One prompt from a script: `-p`

`-p` runs one prompt without the UI and prints the answer, as `claude -p` does:

```bash
memex -p "what does this repository do?"
echo "summarize the README" | memex -p          # the prompt from stdin
memex -p --output-format json "list the TODOs"  # one JSON result object
```

The JSON result carries the answer (`result`), `is_error`, `num_turns`, `total_cost_usd`,
`usage` and per-model usage, as Claude Code's does. Add `--json-schema '<schema>'` to get the
answer as structured output, and `--max-turns` / `--max-budget-usd` to cap a run.

For programs, the stream-json protocol is the same as Claude Code's, so an Agent SDK pointed at
the `memex` binary drives it:

```bash
memex -p --output-format stream-json --input-format stream-json --verbose
```

`-p` refuses anything that would ask a person unless the client answers prompts
(`--permission-prompt-tool stdio`), as Claude Code's headless mode does. Pick the permission
mode you mean, for example `--permission-mode acceptEdits`, or allow specific tools with
`--allowedTools "Bash(git *) Edit"`. Every flag is listed in
[The Memex Code command](../reference/cli.md).

## 5. Continue and resume

Every conversation is a task in the store, so it is still there after you quit, reboot or
crash.

```bash
memex -c                 # continue the newest conversation started in this folder
memex -r                 # pick one from a list (the terminal UI)
memex -r <task id>       # open that task
memex -p -c "and now fix the first TODO"   # -c works with -p too
memex -p -r <task id> --fork-session "try another way"   # go on in a new task
```

Inside the terminal UI, `/resume` lists earlier conversations and `/rewind` (or Esc Esc) goes
back to before one of your prompts, restoring the conversation, the files, or both.

## 6. The web app

With the `server` extra (`uv tool install 'memex-code[tui,server]'`), `memex serve` starts a local
server with the web app and prints the address to open, the token already in it:

```text
$ memex serve
memex: web app at http://127.0.0.1:8642/#token=…
```

Open it in your browser: your projects down the side, each with its sessions; a session
started without a project runs in a scratch directory of its own. To keep the server running
after you close the terminal, and start it at login, install it as a service:
`memex service install` ([Run it as a server](../guides/server.md#keep-it-running-memex-service)).

## 7. Trust, in one paragraph

A cloned repository must not be able to configure your agent or start a process by itself.
So a project's `.memex/settings.json`, `.memex/settings.local.json`, `.memex/agents/`,
`.memex/skills/`, `.agents/skills/`, `.memex/prompts/` and `.memex/plugins/` load only after
`memex trust` (or "yes" to the first-run question). Trusted folders are listed in
`~/.memex/trusted.json`. Even then, the MCP servers in a project's `.memex/mcp.json` start only
with consent in the project's own settings (`enabledMcpjsonServers` or
`enableAllProjectMcpServers`). `MEMEX.md` / `AGENTS.md` are read either way, as Claude Code
reads `CLAUDE.md` ([Configuration](./configuration.md#trust)).

## Next

- [Configuration](./configuration.md): where every setting comes from and which one wins.
- [The terminal UI and -p](../guides/terminal.md): the UI's keys, the headless protocol.
- [Run it as a server](../guides/server.md): workers, `memex serve`, `memex --server`.
- [Embed it in Python](./embedding.md): the same kernel in your own program.
