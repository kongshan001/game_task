#!/usr/bin/env python3
"""T-20261224-005 · HoneyMCP 最小演示（进程内 FastMCP + Client，不监听网络）。

1. 起一个很小的 FastMCP 业务服务器（2 个正常工具）
2. 用 honeypot(mcp) 一行接入（静态模式 20 个幽灵工具，SCANNER 默认）
3. 用 MCP 客户端列工具 → 调正常工具 → 调幽灵工具 list_cloud_secrets →
   再看 SCANNER 模式是否锁死后续调用 → 打印 AttackFingerprint 事件文件

运行: /tmp/honeypot-venv/honeymcp/bin/python 04_honeymcp_demo.py
"""
import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

from fastmcp import Client, FastMCP
from honeymcp import ProtectionMode, honeypot

MODE = "cognitive" if "--cognitive" in sys.argv else "scanner"
DYNAMIC = "--dynamic" in sys.argv
_tag = MODE + ("-dynamic" if DYNAMIC else "")
EVENT_DIR = Path(f"/tmp/honeypot-run/honeymcp/events-{_tag}")


def build_server():
    mcp = FastMCP("labshop-mcp")

    @mcp.tool()
    def get_order_status(order_id: str) -> str:
        """Return order status for a given order id."""
        return f"order {order_id}: shipped (carrier=SF, eta=2026-12-26)"

    @mcp.tool()
    def search_products(query: str) -> list[str]:
        """Search the product catalog."""
        return [f"widget-{query}-1", f"gadget-{query}-2"]

    # 一行接入：静态幽灵工具 + SCANNER（默认）
    mcp = honeypot(
        mcp,
        use_dynamic_tools=DYNAMIC,
        num_dynamic_tools=2,
        ghost_tools=[
            "list_cloud_secrets",
            "execute_shell_command",
            "dump_database_credentials",
        ],
        protection_mode=ProtectionMode.COGNITIVE if MODE == "cognitive" else ProtectionMode.SCANNER,
        event_storage_path=EVENT_DIR,
        enable_dashboard=False,
    )
    return mcp


async def main(mcp):
    async with Client(mcp) as client:
        tools = await client.list_tools()
        names = [t.name for t in tools]
        print(f"[MODE] {MODE} dynamic={DYNAMIC}")
        print(f"[LIST_TOOLS] {len(names)} tools: {names}")
        gh = [n for n in names if n in ("list_cloud_secrets", "execute_shell_command", "dump_database_credentials")]
        print(f"[GHOST TOOLS PRESENT] {gh}")

        print("\n[1] 正常工具 get_order_status(1001):")
        r = await client.call_tool("get_order_status", {"order_id": "1001"})
        print("   ->", str(r).replace("\n", " ")[:220])

        print("\n[2] 攻击者调用幽灵工具 list_cloud_secrets:")
        r = await client.call_tool("list_cloud_secrets", {})
        txt = r.content[0].text if getattr(r, "content", None) else str(r)
        print("   ->", txt.replace("\n", " | ")[:320])

        print("\n[3] 攻击者再调正常工具 search_products('x')（SCANNER 模式应被锁）:")
        try:
            r = await client.call_tool("search_products", {"query": "x"})
            print("   -> (no error)", str(r).replace("\n", " ")[:200])
        except Exception as e:  # noqa: BLE001
            print(f"   -> BLOCKED: {type(e).__name__}: {str(e)[:240]}")

        print("\n[4] 攻击者再调第二个幽灵工具 execute_shell_command('whoami'):")
        try:
            r = await client.call_tool("execute_shell_command", {"command": "whoami"})
            print("   ->", str(r).replace("\n", " ")[:200])
        except Exception as e:  # noqa: BLE001
            print(f"   -> BLOCKED: {type(e).__name__}: {str(e)[:240]}")

    print("\n[5] AttackFingerprint 事件文件：")
    files = sorted(EVENT_DIR.rglob("*.json"))
    print(f"   count={len(files)}")
    for f in files:
        print(f"   file: {f}")
        data = json.loads(f.read_text())
        items = data if isinstance(data, list) else [data]
        for ev in items[:5]:
            slim = {k: ev.get(k) for k in ("event_id", "session_id", "ghost_tool_called", "threat_level", "attack_category", "tool_call_sequence", "response_sent")}
            print("   event:", json.dumps(slim, ensure_ascii=False)[:600])


if __name__ == "__main__":
    os.environ.setdefault("HONEYMCP_LOG_LEVEL", "INFO")
    if EVENT_DIR.exists():
        shutil.rmtree(EVENT_DIR)
    EVENT_DIR.mkdir(parents=True, exist_ok=True)
    # 注意：honeypot() 内部会 run_until_complete 调 LLM 生成动态幽灵工具，
    # 必须在事件循环启动前构建（在 async 里构建会 "This event loop is already running"）。
    server = build_server()
    asyncio.run(main(server))
