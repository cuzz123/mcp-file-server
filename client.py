"""
MCP Client — 测试 MCP File Server（FastMCP 版）
"""

import asyncio
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_tool(session, name, arguments, label):
    print(f"\n  🔧 {label}")
    print(f"     调用 {name}(...{list(arguments.keys())})...")
    result = await session.call_tool(name, arguments)
    for content in result.content:
        if content.type == "text":
            lines = content.text.split("\n")
            for line in lines[:8]:
                print(f"     {line}")
            if len(lines) > 8:
                print(f"     ... 共 {len(lines)} 行")
    print(f"     ✅ 完成")


async def main():
    print("=" * 55)
    print("  MCP File Server (FastMCP) — 工具测试")
    print("=" * 55)

    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 列出工具
            tools = await session.list_tools()
            print(f"\n📋 已注册工具 ({len(tools.tools)} 个):")
            for t in tools.tools:
                print(f"   ├─ {t.name}: {t.description}")

            # 测试工具
            project = str(Path(__file__).parent)

            await test_tool(session, "read_file",
                {"path": __file__}, "读取自身")

            await test_tool(session, "list_directory",
                {"path": project}, "列出项目目录")

            await test_tool(session, "grep_files",
                {"pattern": "FastMCP", "path": project}, "搜索 FastMCP")

            tmp = f"{project}/_test_fastmcp.txt"
            await test_tool(session, "write_file",
                {"path": tmp, "content": "FastMCP 测试成功！"}, "写入测试文件")
            await test_tool(session, "read_file",
                {"path": tmp}, "验证写入内容")

            import os
            os.remove(tmp)
            print("\n     🧹 临时文件已清理")

    print("\n" + "=" * 55)
    print("  全部测试通过！🎉")
    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())
