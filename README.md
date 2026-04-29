# 📁 MCP File Server

> File system tool server built on **Model Context Protocol (FastMCP)**.
> Provides file read/write, directory listing, and text search — accessible by any MCP-compatible client.

## ✨ Tools

| Tool | Description |
|------|-------------|
| `read_file` | Read file contents by absolute path |
| `write_file` | Write content to a file (auto-creates directories) |
| `list_directory` | List files and subdirectories |
| `grep_files` | Search for text in source code files |

## 🚀 Quick Start

### Prerequisites

- Python 3.10+

### Installation

```bash
# Clone the repo
git clone https://github.com/<your-username>/mcp-file-server.git
cd mcp-file-server

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install MCP SDK
pip install mcp
```

### Run

```bash
python server.py
```

The server listens on **STDIO** — it's meant to be consumed by an MCP client (another process).

### Test with bundled client

```bash
python client.py
```

Expected output — all 4 tools tested:

```
📋 已注册工具 (4 个):
   ├─ read_file: 读取指定文件的完整内容
   ├─ write_file: 写入内容到指定文件
   ├─ list_directory: 列出指定目录下的文件和子目录
   └─ grep_files: 在指定目录的所有源代码文件中搜索文本
```

## 🏗️ Architecture

```
MCP Client (LangChain Agent) ──STDIO──→ MCP File Server (FastMCP)
                                              │
                                   ├─ read_file
                                   ├─ write_file
                                   ├─ list_directory
                                   └─ grep_files
```

The server uses **FastMCP** (`mcp.server.fastmcp`), the high-level decorator-based API:

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("file-server")

@mcp.tool()
def read_file(path: str) -> str:
    """读取指定文件的完整内容"""
    ...
```

## 🔌 Integration with LangChain

Use `MultiServerMCPClient` to load these tools into a LangChain agent:

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "file-server": {
        "transport": "stdio",
        "command": "python",
        "args": ["/path/to/server.py"],
    }
})
tools = await client.get_tools()
```

## 📁 Project Structure

```
mcp-file-server/
├── server.py       # FastMCP server with all tools
├── client.py       # Test client
└── requirements.txt
```

## 📝 License

MIT
