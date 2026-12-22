"""Compaction: keep a long task inside its model's context window.

See :class:`~memex_code.plugins.compaction.extension.Compaction`.
"""

from memex_code.plugins.compaction.extension import Compaction, CompactionState

__all__ = ["Compaction", "CompactionState"]
