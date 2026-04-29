"""
MCP File Server — 基于 FastMCP 的文件系统工具集
支持：读取文件、写入文件、目录列表、文本搜索
"""

import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# ── 创建 FastMCP 实例 ──────────────────────────
mcp = FastMCP("file-server", log_level="ERROR")


# ── 文件读取 ───────────────────────────────────
@mcp.tool()
def read_file(path: str) -> str:
    """读取指定文件的完整内容"""
    try:
        p = Path(path).resolve()
        if not p.exists():
            return f"错误：文件不存在 ({path})"
        if not p.is_file():
            return f"错误：路径不是文件 ({path})"
        return p.read_text(encoding="utf-8")
    except PermissionError:
        return f"错误：无权限读取文件 ({path})"
    except Exception as e:
        return f"错误：读取文件失败 — {str(e)}"


# ── 文件写入 ───────────────────────────────────
@mcp.tool()
def write_file(path: str, content: str) -> str:
    """写入内容到指定文件（会覆盖已有内容），父目录不存在时自动创建"""
    try:
        p = Path(path).resolve()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"成功：已写入 {len(content)} 字符到 {path}"
    except PermissionError:
        return f"错误：无权限写入文件 ({path})"
    except Exception as e:
        return f"错误：写入文件失败 — {str(e)}"


# ── 目录列表 ───────────────────────────────────
@mcp.tool()
def list_directory(path: str) -> str:
    """列出指定目录下的文件和子目录"""
    try:
        p = Path(path).resolve()
        if not p.exists():
            return f"错误：目录不存在 ({path})"
        if not p.is_dir():
            return f"错误：路径不是目录 ({path})"

        entries = []
        for entry in sorted(p.iterdir()):
            prefix = "📁" if entry.is_dir() else "📄"
            size = "" if entry.is_dir() else f" ({entry.stat().st_size} B)"
            entries.append(f"{prefix} {entry.name}{size}")

        if not entries:
            return f"目录为空: {path}"

        result = [f"📂 {path}", f"共 {len(entries)} 项", ""] + entries
        return "\n".join(result)
    except PermissionError:
        return f"错误：无权限访问目录 ({path})"
    except Exception as e:
        return f"错误：列出目录失败 — {str(e)}"


# ── 文本搜索 ───────────────────────────────────
@mcp.tool()
def grep_files(pattern: str, path: str = ".") -> str:
    """在指定目录的所有源代码文件中搜索文本"""
    try:
        p = Path(path).resolve()
        if not p.exists():
            return f"错误：路径不存在 ({path})"

        matches = []
        for file_path in p.rglob("*"):
            if file_path.is_file() and file_path.suffix in (
                ".py",
                ".md",
                ".txt",
                ".json",
                ".yaml",
                ".yml",
                ".js",
                ".ts",
                ".html",
                ".css",
                ".toml",
                ".cfg",
            ):
                try:
                    for i, line in enumerate(
                        file_path.read_text(encoding="utf-8").split("\n"), 1
                    ):
                        if pattern in line:
                            matches.append(
                                f"{file_path}:{i}: {line.strip()[:120]}"
                            )
                            if len(matches) >= 50:
                                break
                except (UnicodeDecodeError, PermissionError):
                    continue
            if len(matches) >= 50:
                break

        if not matches:
            return f"未找到包含 '{pattern}' 的文件"

        result = [f"🔍 搜索 '{pattern}' — 找到 {len(matches)} 处匹配", ""] + matches
        return "\n".join(result)
    except Exception as e:
        return f"错误：搜索失败 — {str(e)}"


# ── 启动入口 ───────────────────────────────────
if __name__ == "__main__":
    mcp.run(transport="stdio")
