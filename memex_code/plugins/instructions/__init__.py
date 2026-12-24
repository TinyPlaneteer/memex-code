"""Instruction files: Claude Code's layers in memex's places (``MEMEX.md``:
managed, user, project and local, with ``@path`` imports and
``.memex/rules``), the cross-vendor ``AGENTS.md``, and the auto memory
index."""

from memex_code.plugins.instructions.extension import (
    DEFAULT_INSTRUCTIONS_FILENAMES,
    Instructions,
    render_file,
    render_instructions,
)

__all__ = ["DEFAULT_INSTRUCTIONS_FILENAMES", "Instructions", "render_file",
           "render_instructions"]
