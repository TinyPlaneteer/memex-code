"""The ``git`` function a command that only reads with ``git`` runs under:
a repository's own config, hooks and helper programs run nothing, and a
repository planted in the workspace is refused."""

from __future__ import annotations

import shlex

from memex_code.core.tool import ToolContext
from memex_code.toolkit.shell_syntax import parse
from memex_code.toolkit.tools import Workspace

#: ``git`` subcommands that only read (those the permissions plugin can let
#: through without asking).
_GIT_READ_SUBCOMMANDS = frozenset(
    "log show diff whatchanged shortlog status ls-files ls-tree blame rev-parse cat-file "
    "describe grep reflog merge-base name-rev count-objects branch tag remote config "
    "stash".split())
#: Global ``git`` options whose value is the next word.
_GIT_GLOBAL_VALUED = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env",
                      "--super-prefix")
#: Settings a reading ``git`` runs with over any repository's own: no
#: fsmonitor hook, hooks, pager, signature program or transport (a lazy
#: fetch), and (git 2.38+) no repository found by walking into a bare one.
_GIT_SAFE_CONFIG = ("core.fsmonitor=", "core.hooksPath=/dev/null", "core.pager=cat",
                    "safe.bareRepository=explicit", "protocol.allow=never",
                    "log.showSignature=false", "gpg.program=false",
                    "gpg.openpgp.program=false", "gpg.x509.program=false",
                    "gpg.ssh.program=false")
#: A ``git`` function every reading command runs under: it runs ``git``
#: with :data:`_GIT_SAFE_CONFIG` and without external diff programs or
#: ``textconv`` filters, and with a guard (:data:`_GIT_GUARD`) refuses a
#: repository planted in the workspace.
_GIT_FUNCTION = """git() {
  local _memex_pre=() _memex_sub=() _memex_dir _memex_top _memex_named
  while [ "$#" -gt 0 ]; do
    case "$1" in
      @VALUED@) [ "$#" -ge 2 ] || break; _memex_pre+=("$1" "$2"); shift 2 ;;
      -*) _memex_pre+=("$1"); shift ;;
      *) break ;;
    esac
  done
@GUARD@  case "${1-}" in
    diff|log|show|whatchanged) _memex_sub=("$1" --no-ext-diff --no-textconv); shift ;;
    blame) _memex_sub=(blame --no-textconv); shift ;;
    stash) if [ "${2-}" = show ]; then
        _memex_sub=(stash show --no-ext-diff --no-textconv); shift 2; fi ;;
    reflog) case "${2-}" in
        expire|delete|drop|exists|list) ;;
        show) _memex_sub=(reflog show --no-ext-diff --no-textconv); shift 2 ;;
        *) _memex_sub=(reflog show --no-ext-diff --no-textconv); shift ;;
      esac ;;
  esac
  command git "${_memex_pre[@]+"${_memex_pre[@]}"}" @CONFIG@ \\
    "${_memex_sub[@]+"${_memex_sub[@]}"}" "$@"
}
""".replace("@VALUED@", "|".join(_GIT_GLOBAL_VALUED)).replace(
    "@CONFIG@", " ".join(f"-c {c}" for c in _GIT_SAFE_CONFIG))
#: The refusal of a repository whose git directory is not a ``.git``
#: directory or the one a ``.git`` file at its top names, when it lies under
#: the guard root (``@ROOT@``) or has a work tree: one written as plain files
#: (a bare repository committed into the workspace, or one a model wrote in
#: another directory it may write), whose config its author wrote and whose
#: filters a read of the work tree runs. A clone cannot carry a ``.git``
#: file, so a worktree's or a separate git directory passes, and so does a
#: bare repository elsewhere (no work tree: no filter runs).
_GIT_GUARD = """  if _memex_dir=$(command git "${_memex_pre[@]+"${_memex_pre[@]}"}" \\
      -c core.fsmonitor= rev-parse --absolute-git-dir 2>/dev/null) \\
      && _memex_dir=$(cd "$_memex_dir" 2>/dev/null && pwd -P); then
    case "$_memex_dir" in
      */.git|*/.git/*) ;;
      *) case "$_memex_dir/" in
          @ROOT@/*) _memex_top=1 ;;
          *) _memex_top=$(command git "${_memex_pre[@]+"${_memex_pre[@]}"}" \\
               -c core.fsmonitor= rev-parse --is-bare-repository 2>/dev/null) || _memex_top=
            [ "$_memex_top" = true ] && _memex_top= || _memex_top=1 ;;
        esac
        if [ -n "$_memex_top" ]; then
          _memex_top=$(command git "${_memex_pre[@]+"${_memex_pre[@]}"}" -c core.fsmonitor= \\
             rev-parse --show-toplevel 2>/dev/null) || _memex_top=
          _memex_named=
          if [ -n "$_memex_top" ] && [ -f "$_memex_top/.git" ]; then
            _memex_named=$(cd "$(command git -C "$_memex_top" -c core.fsmonitor= \\
              rev-parse --absolute-git-dir 2>/dev/null)" 2>/dev/null && pwd -P)
          fi
          if [ "$_memex_named" != "$_memex_dir" ]; then
            printf 'git: refused the repository at %s: not a .git directory\\n' \\
              "$_memex_dir" >&2; return 128
          fi
        fi ;;
    esac
  fi
"""


def git_prelude(command: str, guard_root: str = "") -> str:
    """:data:`_GIT_FUNCTION` when ``command`` runs ``git`` only to read
    (every ``git`` in it has a :data:`_GIT_READ_SUBCOMMANDS` subcommand),
    so whatever directory it reads in, a repository's config runs nothing;
    ``""`` otherwise (a ``git commit`` keeps its hooks). With
    ``guard_root`` (a canonical directory) it also carries
    :data:`_GIT_GUARD` for that root."""
    parsed = parse(command)
    if parsed.opaque:
        return ""
    found = False
    for cmd in parsed.commands:
        argv = cmd.argv
        if not argv or argv[0] != "git":
            continue
        found = True
        i = 1
        while i < len(argv) and argv[i].startswith("-"):
            i += 2 if argv[i] in _GIT_GLOBAL_VALUED else 1
        if i >= len(argv) or argv[i] not in _GIT_READ_SUBCOMMANDS:
            return ""
    if not found:
        return ""
    guard = _GIT_GUARD.replace("@ROOT@", shlex.quote(guard_root)) if guard_root else ""
    return _GIT_FUNCTION.replace("@GUARD@", guard)


def guard_root(ws: Workspace, ctx: ToolContext) -> str:
    """The root :func:`git_prelude` refuses planted repositories under: the
    workspace, unless a person approved this command (it then runs
    hardened, as approved)."""
    return "" if ctx.approved else ws.root
