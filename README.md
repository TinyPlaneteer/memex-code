<p align="center">
  <h1 align="center">Memex Code</h1>
</p>

<h3 align="center">The Claude Code–compatible coding agent you can self-host on many workers.</h3>

<p align="center">
  Claude Code–compatible · one Postgres, any number of workers · any worker continues any task · waiting holds no process
</p>

<p align="center">
  <a href="https://github.com/TinyPlaneteer/memex-code/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/TinyPlaneteer/memex-code/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/TinyPlaneteer/memex-code/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/license-Apache--2.0-blue"></a>
  <a href="https://github.com/TinyPlaneteer/memex-code/tree/main/docs"><img alt="Docs" src="https://img.shields.io/badge/docs-Memex%20Code-8b5cf6"></a>
</p>

<p align="center">
  <a href="https://github.com/TinyPlaneteer/memex-code/tree/main/docs">Docs</a> ·
  <a href="https://github.com/TinyPlaneteer/memex-code/blob/main/docs/start/quickstart.md">Quickstart</a> ·
  <a href="https://github.com/TinyPlaneteer/memex-code/blob/main/docs/how-it-works/index.md">How it works</a> ·
  <a href="https://github.com/TinyPlaneteer/memex-code/blob/main/docs/benchmarks.md">Benchmarks</a> ·
  <a href="https://github.com/TinyPlaneteer/memex-code/blob/main/README.zh-CN.md">中文</a>
</p>

---

**Memex Code** is a coding agent that looks like Claude Code to the model and runs like a server
program for you. The model gets Claude Code's tools, prompt rules, reminders and request shape,
so the habits models learned on Claude Code carry over, and your Claude Code settings, hooks,
skills, agents, MCP servers and plugins work too. Underneath, every task is a log in a store:
point any number of workers at one Postgres and any of them continues any task, while a task
that waits for a person holds no process at all. It also runs on one laptop with SQLite, in your
terminal or embedded in Python.

<p align="center">
  <img alt="Memex Code 欢迎界面（v2.1.99）" src="https://raw.githubusercontent.com/TinyPlaneteer/memex-code/main/tui/screenshots/memex-code-welcome.png" width="760">
</p>

## Why Memex Code

- 🌐 **Self-host it on many workers.** One Postgres store, any number of `memex worker`
  processes, `memex serve` in front. No worker owns a task: each step is claimed, run and
  appended to the task's log, so the next step can run anywhere. A deploy, a crash or a lost
  machine only moves the task to another worker; a tool call that was in flight is reported to
  the model as "outcome unknown", never silently run twice.
- ⏸️ **Waiting holds no process.** An approval, a question for a person, a sub-agent or a
  timer parks the task: it is a row and a log in the store, with no process or worker behind
  it, until the answer arrives minutes or weeks later.
- 🧠 **Claude Code–compatible, and checked.** Tool names and schemas, prompt rules, reminders
  and context compaction follow Claude Code. `make parity` replays recorded Claude Code
  sessions against Memex Code offline and compares every request it sends; each accepted difference
  is listed with its reason. Settings, hooks, skills, agents, MCP servers and plugin folders
  use Claude Code's formats.
- 💻 **Starts on a laptop.** The same code runs on SQLite in one process: a terminal UI,
  `memex -p`, or a library in your Python program.
- 🔌 **Every way in.** A full-screen terminal UI, Claude Code's `-p` and `stream-json`
  protocol (point an Agent SDK at it), ACP for Zed and other editors, an HTTP / WebSocket
  API and a Python SDK; a web app and a desktop app, both experimental and built from source.
- 🤖 **Any model.** Claude, DeepSeek, or anything behind an OpenAI-compatible or Responses
  endpoint, including your own vLLM or gateway.
- 🧩 **Everything is a plugin.** Files, shell, permissions, hooks, skills, sub-agents, MCP,
  memory and compaction all sit behind one `Extension` interface. The built-ins load exactly
  like yours.
- 🔒 **Nothing phones home.** No telemetry, no log upload, no update check. The only traffic is
  to the model provider you configure, plus the tools the model calls under your permission
  rules.

## Benchmarks

Both agents driven by the same model, DeepSeek V4.1 Flash (effort `high`), not a Claude
model; same tasks, same limits, same machine:

| Benchmark | Memex Code | Claude Code | Difference (standard error) |
|---|---|---|---|
| SWE-rebench 07-2026 (111 tasks, 2 runs pooled) | 50.5 % | 45.0 % | +5.4 (3.6) |
| Cost per run of the 111 tasks | $5.01–5.77 | $5.70–6.25 | |

On par or slightly ahead: the difference is about 1.5 standard errors, not significant, and a
single run moves by about ±5 points. Every run, the retries and the tasks with leaked answers
are in [the full benchmark report](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/benchmarks.md).

## Quickstart

You need Python 3.11+.

```bash
uv tool install 'memex-code[tui]'     # or: pip install 'memex-code[tui]'

export ANTHROPIC_API_KEY=sk-ant-...   # or see "Other models" below
export MEMEX_MODEL=claude-sonnet-5-5

memex                                 # full-screen terminal UI in this directory
memex -p "what does this repository do?"   # one prompt, print the answer
```

<details>
<summary><b>Other models</b> (DeepSeek, OpenAI-compatible, your own gateway)</summary>

```bash
export MEMEX_PROVIDER=openai_compat MEMEX_BASE_URL=https://api.deepseek.com/v1
export MEMEX_MODEL=deepseek-flash MEMEX_API_KEY=...
```

For `openai_compat` the base URL ends in `/v1`; for `anthropic` it is the host only; for
`openai_responses` it is the whole `…/v1/responses` URL. The same settings are flags
(`--model`, `--provider`, `--base-url`) or keys in `~/.memex/config.toml`. More in
[Models and providers](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/guides/models.md).

</details>

<details>
<summary><b>Day-to-day</b></summary>

- `memex -c` continues the newest conversation in this directory; `memex -r` lists them.
- Project instructions come from `MEMEX.md`, or `AGENTS.md` when there is none.
- Skills load from `.memex/skills` and `.agents/skills`, in the project and in your home.
- A project's own `.memex/` settings, agents, skills and plugins load only after `memex trust`.
- `memex -p --output-format stream-json --input-format stream-json --verbose` speaks Claude
  Code's SDK protocol, so a Claude Agent SDK can drive it.

</details>

<details>
<summary><b>Optional extras</b></summary>

| Extra | Adds |
|---|---|
| `tui` | the terminal UI (`memex-tui`, released with Memex Code at the same version) |
| `acp` | `memex acp`: an Agent Client Protocol agent for Zed and other editors |
| `server` | `memex serve`: the HTTP / WebSocket API |
| `postgres` | a Postgres store, for many workers |
| `keyring` | `{keyring:service/user}` secret references in plugin settings |

Several at once: `uv tool install 'memex-code[tui,server,postgres]'`.

</details>

## Deploy on many machines

One Postgres store, any number of workers, an HTTP API in front:

```bash
export MEMEX_STORE=postgres://memex:...@db.internal/memex
memex worker --concurrency 16             # on every worker machine
memex serve --no-worker --host 0.0.0.0    # the API (bearer token required)
memex --server http://api.internal:8642   # the terminal UI against it
```

A worker that dies leaves nothing behind: another claims its tasks where their logs stop.
See [Run it as a server](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/guides/server.md). To try it on one
Docker host, [`deploy/`](https://github.com/TinyPlaneteer/memex-code/tree/main/deploy) has a Dockerfile and
a compose file with Postgres, `memex serve` and three workers:
[Deploy with Docker](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/guides/docker.md).

## Embed it in Python

```python
import asyncio
import memex_code
from memex_code.core.events import ModelReplied

async def main() -> None:
    store = memex_code.store("sqlite:///tasks.db")
    agents = {a.name: a for a in memex_code.default_agents("claude-sonnet-5-5")}
    model = memex_code.provider("anthropic", api_key="sk-ant-...")
    runtime = memex_code.Runtime(store=store, agents=agents, provider_for=lambda _name: model)
    client = memex_code.Client(store)
    task = await client.create("main", "What does this repository do?", config={"cwd": "."})
    await runtime.run_until_idle()
    replies = [r.event for r in await client.events(task) if isinstance(r.event, ModelReplied)]
    print(replies[-1].response.message.text)

asyncio.run(main())
```

`memex_code.LocalApp` puts a store, a worker and a client in one process; `memex_code.connect(url)` gives
a client for a store URL or a `memex serve` server. See
[Embedding](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/start/embedding.md).

## Extend it

Write a plugin in Python and ship it as an entry point, or drop a single file into
`~/.memex/plugins/`. Agents are markdown files in Claude Code's format, prompts have names you
can override, and Claude Code plugin directories load as they are.
[Write a plugin](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/guides/plugins.md) ·
[Compared with Claude Code, pi and DeepSeek Harness](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/operations/comparison.md)

## How it works

```
 terminal UI · -p / stream-json · ACP · HTTP API · web · desktop · Python
                              │  one client API
                              ▼
                ┌─────────────────────────────┐
                │  store: one log per task     │   SQLite or Postgres
                └─────────────────────────────┘
                   ▲ claim · fold · step · append
        worker  worker  worker …   (plugins build what the model sees)
```

A worker claims a task, replays its log into state, makes one model call, runs the tools and
appends what happened. Every write names the position it expects and the claim it holds, so a
frozen worker that lost its claim can never write again.
[How it works](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/how-it-works/index.md) explains every part and why.

## Contributing

Issues and pull requests are welcome. Start with [CONTRIBUTING.md](https://github.com/TinyPlaneteer/memex-code/blob/main/CONTRIBUTING.md); the
vocabulary is in [CONTEXT.md](https://github.com/TinyPlaneteer/memex-code/blob/main/CONTEXT.md) and the design decisions in
[docs/adr/](https://github.com/TinyPlaneteer/memex-code/blob/main/docs/adr/index.md). Security reports: [SECURITY.md](https://github.com/TinyPlaneteer/memex-code/blob/main/SECURITY.md). Changes:
[CHANGELOG.md](https://github.com/TinyPlaneteer/memex-code/blob/main/CHANGELOG.md).

## License

[Apache-2.0](https://github.com/TinyPlaneteer/memex-code/blob/main/LICENSE)

Memex Code is based on and derived from the original noeta project ([https://github.com/initxy/noeta](https://github.com/initxy/noeta)), which is Copyright 2026 The Noeta Authors and licensed under the Apache License, Version 2.0 (see LICENSE). Modifications and additions in Memex Code are Copyright 2026 Memex Code contributors. Memex Code is an independent fork and is not affiliated with or endorsed by the original project or its authors.
