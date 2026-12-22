"""MCP: tools from Model Context Protocol servers (stdio, Streamable HTTP, the
legacy HTTP+SSE pair, WebSocket), with OAuth sign-in for remote ones.

``Mcp`` is the extension; ``McpServer`` is what a host configures; prompts and
resources are reached through the helpers in :mod:`memex_code.plugins.mcp.prompts`.
"""

from memex_code.plugins.mcp.config import (
    MCP_PREFIX,
    McpConfigError,
    McpError,
    McpServer,
    make_tool_name,
)
from memex_code.plugins.mcp.extension import Mcp, ServersFn
from memex_code.plugins.mcp.pool import McpPool, default_pool
from memex_code.plugins.mcp.prompts import (
    McpPrompt,
    McpResource,
    expand_prompt,
    list_prompts,
    list_resources,
    read_resource,
)

__all__ = [
    "MCP_PREFIX",
    "Mcp",
    "McpConfigError",
    "McpError",
    "McpPool",
    "McpPrompt",
    "McpResource",
    "McpServer",
    "ServersFn",
    "default_pool",
    "expand_prompt",
    "list_prompts",
    "list_resources",
    "make_tool_name",
    "read_resource",
]
