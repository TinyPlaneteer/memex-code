# Web, desktop and editors

Besides the [terminal UI](./terminal.md), Memex Code has a web app (`web/`), a desktop app
(`desktop/`) and an Agent Client Protocol agent for editors (`memex acp`). This page says how to
run each and how to attach any of them to a server.

## One API underneath

Every front end is a translation of the same client API (`memex_code/core/client.py`: create, send,
answer, cancel, read, watch). None of them holds task state: what they show is read from the
task's log, so the same task can be opened in the terminal, then in the browser, then in an
editor, and each sees the whole conversation.

<Diagram name="guide-ways-in" caption="Every way in ends at the one client API; the store and the workers behind it are the same" />

| Front end | Talks to | Code |
|---|---|---|
| Terminal UI | `AppAPI`: `LocalApp` in process, `RemoteApp` with `--server` | `tui/`, `memex_code/host/app.py`, `memex_code/host/remote.py` |
| `memex -p`, Agent SDK | Claude Code's stream-json protocol, in process | `memex_code/cli/headless.py`, `memex_code/host/stream_json.py` |
| Web app | `memex serve`'s HTTP API | `web/src/api/client.ts`, `memex_code/host/http.py` |
| Desktop app | the web app, over a `memex serve` it starts | `desktop/src/server.ts` |
| Editors (Zed, JetBrains, Neovim, …) | ACP on stdio, in process or `--server` | `memex_code/host/acp.py` |
| Your program | `memex_code.Client` / `memex_code.LocalApp`, or `memex_code.RemoteClient` | [Python API](../reference/python-api.md) |

A new outside protocol is another translation in `memex_code/host`, never a second API.

## The web app

The web app ships inside the `memex` package: there is nothing to build. With the `server`
extra installed (`uv tool install 'memex-code[tui,server]'`), start a server and open the address it
prints:

```bash
memex serve
# memex serve: http://127.0.0.1:8642/#token=…
```

Every start prints that line on stderr, token included, so the address opens the page signed
in. The part after `#` never reaches the server: the page keeps the token in the browser's
storage and drops it from the address. The server keeps its token across restarts, so a
bookmark goes on working; "Disconnect" forgets it in this browser. Opened without a token, the
page asks for it once.

### Keep it running

`memex serve` runs in the foreground. To have it start at login and come back after a crash,
install it as a user service of the operating system (systemd on Linux, launchd on macOS):

```bash
memex service install            # takes the same flags as memex serve
memex service status             # is it running, and its addresses
memex service logs
```

`restart`, `stop`, `start` and `uninstall` do what they say, and `memex update` restarts an
installed service after upgrading. What it writes and where: [the Memex Code command](../reference/cli.md#memex-service).

### From another machine

`memex serve` answers on `127.0.0.1` only by default. Two ways to reach it from elsewhere:

- **Bind every address**: `memex serve --host 0.0.0.0` (or `Memex Code service install --host
  0.0.0.0`). It prints one address per name and IP of this machine, each with the token, and
  answers those names without `--allow-host`; add `--allow-host` for any other name it is
  reached by (a DNS alias, a proxy). Traffic is plain HTTP, so keep it to a network you trust.
- **An SSH tunnel**, leaving the server on loopback: `ssh -L 8642:127.0.0.1:8642 that-machine`,
  then open the address the server printed on your own machine.

### The page

It is laid out as a local workbench. The left column starts with **New session**, then lists
your projects: folders, by name (hover for the path), each with its sessions newest first, a
status dot (running, needs you, waiting, ended) and how long ago each last moved. A project is a
folder you added, or the folder of a session you already have. Pick a project and the main pane
shows its name and path above the composer: the next session runs there. A project's **+** starts
a session in it directly; its **⋯** menu removes a project you added (its sessions stay). The
search box narrows every project's sessions at once; **Archived** at the bottom lists the
archived ones. The page remembers the project you last opened.

With no project picked, a new session gets a scratch folder of its own,
`~/.memex/scratch/<date>/<id>/` (under `MEMEX_HOME`): somewhere to try a thing without choosing
a folder first. Those sessions are listed after the projects under **Scratch**, grouped by day,
newest first. Picking **Scratch**, or **Use a scratch folder instead** under a picked project,
makes the next session a scratch one again. Scratch cannot be removed and has no **+**.

**Add project** (the **+** beside "Projects") opens a folder picker over the server's machine:
walk into a folder or type a path, then add it. Any existing directory can be a project; a path
that does not exist, or is not a directory, is refused with the reason.

The main pane has a streamed markdown transcript, tool cards (Bash output, edits as diffs,
sub-agents nested), approval cards with Claude Code's choices, `AskUserQuestion` forms, plan
review, the todo panel, the slash-command menu, `@` mentions completed from the session's folder,
image paste and drop, mode and model pickers, usage and context fill, rewind, rename, light and
dark themes and a phone-sized layout (`web/screenshots/README.md` lists each with a screenshot).

The page's files are served without a token (they hold none) with a content security policy
that lets the page talk only to its own server. A page served from somewhere else may call the
API only from an origin you name: `memex serve --allow-origin https://ui.example.com`.

What it does not have: cloud environments, repository and branch pickers (Memex Code runs in folders
on the server's machine), a terminal pane and a file tree. A session cannot be deleted, since
the store keeps every task's log; archive hides it.

### Developing the page

The page's source is `web/` (React and Vite). `npm run dev` there runs Vite and proxies the API
to a running `memex serve` (`MEMEX_SERVER`, default `http://127.0.0.1:8642`); `npm run build`
writes `web/dist`, which `memex serve --web web/dist` serves instead of the bundled copy.
`make frontends` runs every front end's tests.

## The desktop app

The desktop app is the web app in its own window, over a local `memex serve` it starts and
stops. Installers for macOS (`.dmg`) and Linux (`.AppImage`, `.deb`) are attached to each
[GitHub Release](https://github.com/TinyPlaneteer/memex-code/releases). They are not signed: on macOS,
right-click the app and choose **Open** the first time (double-clicking says it cannot be
checked); an AppImage needs `chmod +x` first. The app does not carry Memex Code itself: install it on
the same machine with the server extra (`uv tool install 'memex-code[tui,server]'`); when it is
missing the window shows that line.

Nothing to connect or paste: on launch it finds `memex`, picks a free loopback port, makes a
fresh token for that run, and starts

```text
memex serve --host 127.0.0.1 --port <free port> --web <the app's web files>
```

in your home directory, with the token in the server's environment (`MEMEX_SERVER_TOKEN`),
never on its command line (`desktop/src/server.ts`). Quitting stops the server.

It looks for `memex` on `PATH` and in `~/.local/bin`, `/opt/homebrew/bin` and `/usr/local/bin`
(an app started from the Dock does not get the login shell's `PATH`); set
`MEMEX_DESKTOP_MEMEX` or `memexPath` in the app's `settings.json` (Settings, `⌘,`) to name
another.

**Add project** (the column's **+**, File > Add Project…, `⌘O`) opens the system's folder
picker and saves the folder as one of the server's projects, wherever it is. The window opens on
the project you last used (none: new sessions get scratch folders, as in the browser). When the
local server dies the window shows its last output, and View > Reload starts it again. It also
raises a system notification when a session needs you or finishes while the window is in the
background.

The desktop app only ever runs its own local server; to work on another machine's, open the web
app that server serves.

To build it yourself: `cd desktop && npm install && npm start` (it uses `../web/dist`; `npm run
web` builds it), and `npm run dist` writes the installers to `desktop/release/`.

## Plugins in the web and desktop apps

The plugins button in the header (or `/plugins`) opens the plugins dialog. **Installed** lists
the agent's plugins with their parts and anything wrong with them: switch one off for this
session (from its next turn on; the `config` signal's `plugins_off`) or for new sessions (the
machine's default), or remove one ([which plugins can be switched](../reference/plugins.md#switching-a-plugin-off)). **Discover** lists what the configured marketplaces offer
and installs one only after showing its source, commit and parts; a path or a pinned git URL
can be typed in too. Installing and removing over HTTP work on a loopback server (the desktop
app's) or one started with `--allow-plugin-install`; anywhere else the dialog says so.

What a session's plugins show without code of their own (`Extension.ui`) appears under the
composer: status items in the status line, widgets above or below the box, notices that close.
The page asks for them again shortly after the session's log moves.

A plugin with a web part (see [Write a plugin › A web part](./plugins.md#a-web-part)) runs in
the page while the open session runs it: the page imports its module from the server, calls
its `activate(ctx)`, and withdraws everything it added when it is switched off or you leave the
session. Its components go into the page's slots: `statusbar` (the line under the composer,
after the model picker; a negative `order` puts one before it), `sidebar` (the column beside
the conversation), `settings` (the dialog's Settings tab), `session.header` (the session's
title), `composer`, `tool:<Tool>` (a tool card's body), `request:<Tool>` (what an approval or
question card shows of the call it asks about), `record:<plugin>/<kind>` (a record in the
conversation), `codeblock:<language>` (a fenced block in rendered markdown) and `theme`. A
contribution that throws shows its plugin's name in its place, and the dialog names a plugin
whose web part failed to load or that waited in vain for another plugin's slot. In the desktop
app `ctx.desktop` is its bridge (`project`, `chooseProject`, `setProject`, `notify`); in a browser it is
`null`.

The built-in plugins' views come the same way, from their own web parts in the page's
`web/src/plugins/<name>/`: the task list (`todos`), the permission mode picker and Shift+Tab
(`permissions`), the plan to review (`plan_mode`), the auto-compact countdown (`compaction`),
the session's title (`title`), the shell and file tools' cards with their diffs (`shell`,
`fs`), sub-agents and workflow runs (`subtasks`, `workflow`), review findings (`findings`), and
the Settings tab's memory, MCP and hooks sections. Switch one off for a session and its view
goes with it; a tool no plugin gives a view of gets a plain card (its input, its output).
Approvals and questions, rewind, the conversation and the model picker are the page's own.

## Editors: `memex acp`

`memex acp` serves the [Agent Client Protocol](https://agentclientprotocol.com) on stdin and
stdout, so Zed, JetBrains IDEs, Neovim and other ACP clients can run Memex Code as their agent. It
needs the `acp` extra:

```bash
uv tool install --reinstall 'memex-code[tui,acp]'
```

In Zed, add it to `settings.json`:

```json
{
  "agent_servers": {
    "memex": { "command": "memex", "args": ["acp"] }
  }
}
```

Model and provider come from Memex Code's own settings, as for the terminal UI (the editor's
environment is passed to the process, so `MEMEX_MODEL` and `MEMEX_API_KEY` set there work too).
`--effort` (or `MEMEX_EFFORT`, `config.toml` `effort`) and `--permission-mode` in `args`
(`["--permission-mode", "acceptEdits", "acp"]`) set every new session's starting effort and mode.

How it maps (`memex_code/host/acp.py`):

- **One ACP session is one Memex Code task.** `session/new` creates a task in the editor's directory;
  `session/load` opens an existing one and replays its history. What the task records is
  translated into ACP session updates as it lands: text, thoughts, tool calls with their kind and
  diff, the plan (todos).
- **Approvals** go to the editor as ACP permission requests, with the same choices as a card in
  the terminal (an edit's diff on it); a sub-agent's approvals come up the same way. ACP has no
  question form: an `AskUserQuestion` shows as text with its options, and your next prompt
  answers it.
- **Modes and model** are the session's modes (the permission modes the task offers) and a
  model option (the catalog's models and aliases, plus `default`, the agent's own model).
- **Slash commands** are the agent's plugin commands, plus four of the adapter's own:
  `/model [name]`, `/context`, `/cost` and `/rewind [n] [both|conversation|code]` (files are put
  back here; the conversation before that prompt goes on in a new session to load).
- **MCP servers the editor names** for a session are passed to the MCP plugin for that task tree
  only, and kept in memory: their environment and headers are credentials and never enter the
  task's log.
- **Images and embedded context** in a prompt are accepted.

## Attach to a server

The terminal UI and `memex acp` can drive a server's tasks instead of running them here; the web
and desktop apps always do.

```bash
# on the server
memex serve --host 0.0.0.0           # prints its addresses, each with #token=…

# on your machine
export MEMEX_SERVER_TOKEN=...                   # the token from that address
memex --server http://api.internal:8642         # the terminal UI
memex acp --server http://api.internal:8642     # an editor (put this in agent_servers)
```

`memex serve` always requires a bearer token (`--no-token` only on a loopback address). On the
server's own machine a client finds the token by itself, so `MEMEX_SERVER_TOKEN` is needed only
from elsewhere ([Run it as a server › The token](./server.md#the-token)). Before it starts, a
client checks the server answers `GET /agents` with the token and says what is wrong when it
does not (`memex_code/cli/server_token.py`).

A front end attached to a server needs no model of its own. A new task runs on the server's
model, and in a scratch folder of its own unless `--cwd PATH` names a directory on the server
(any existing one) or `--model` names a model. Plugins, agents, skills and settings are the
server's: `--plugin-dir` and the other flags that shape the tasks run here (`--settings`,
`--mcp-config`, `--allowedTools`, …) are refused, and `/reload-plugins` asks you to restart the
workers. A request may set only the task config a client may (model, effort, permission mode,
…); `bypassPermissions` is refused when the server was started with
`--disable-bypass-permissions`. `memex -p` always runs here and refuses `--server`; a program that
wants the headless protocol against a server uses its `/stream-json` WebSocket.

Deployment, workers, workspaces and the token in depth: [Run it as a server](./server.md); every
endpoint: [HTTP / WebSocket API](../reference/http-api.md).
