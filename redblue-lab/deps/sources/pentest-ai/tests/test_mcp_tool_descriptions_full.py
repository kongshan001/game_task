"""Every MCP tool publishes its whole docstring as its description.

fastmcp 4 keeps only the text before a docstring's first ``Returns:``-style
section, which cut run_probe's workflow and the return shapes the outer LLM
reads.
"""
from __future__ import annotations

import asyncio
import inspect


def test_every_tool_description_is_its_full_docstring():
    import mcp_server.server as s

    for tool in asyncio.run(s.mcp.list_tools()):
        assert (tool.description or "").strip() == (inspect.getdoc(tool.fn) or "").strip(), tool.name
