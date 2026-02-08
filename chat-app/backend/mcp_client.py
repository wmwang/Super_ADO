"""
MCP Client
透過 subprocess 與 MCP Server 溝通
"""

import asyncio
import json
import os
import subprocess
from typing import Any


class MCPClient:
    """MCP Client for communicating with ado-mcp-server"""

    def __init__(self, mcp_server_path: str = None):
        self.mcp_server_path = mcp_server_path or os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "ado-mcp-server"
        )
        self.process = None
        self._request_id = 0

    async def start(self):
        """啟動 MCP Server 程序"""
        # 確保已 build
        dist_path = os.path.join(self.mcp_server_path, "dist", "index.js")
        if not os.path.exists(dist_path):
            raise RuntimeError(
                f"MCP Server not built. Please run 'npm run build' in {self.mcp_server_path}"
            )

        self.process = await asyncio.create_subprocess_exec(
            "node",
            dist_path,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={**os.environ},
            cwd=self.mcp_server_path,
        )

        # 發送初始化請求
        await self._send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "chat-app", "version": "1.0.0"},
        })

    async def stop(self):
        """停止 MCP Server 程序"""
        if self.process:
            self.process.terminate()
            await self.process.wait()
            self.process = None

    async def _send_request(self, method: str, params: dict) -> dict:
        """發送 JSON-RPC 請求"""
        if not self.process:
            raise RuntimeError("MCP Server not started")

        self._request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self._request_id,
            "method": method,
            "params": params,
        }

        request_line = json.dumps(request) + "\n"
        self.process.stdin.write(request_line.encode())
        await self.process.stdin.drain()

        # 讀取回應
        response_line = await self.process.stdout.readline()
        if not response_line:
            stderr = await self.process.stderr.read()
            raise RuntimeError(f"MCP Server error: {stderr.decode()}")

        response = json.loads(response_line.decode())
        if "error" in response:
            raise RuntimeError(f"MCP error: {response['error']}")

        return response.get("result", {})

    async def call_tool(self, name: str, arguments: dict) -> Any:
        """呼叫 MCP 工具"""
        result = await self._send_request("tools/call", {
            "name": name,
            "arguments": arguments,
        })
        
        # 解析工具回傳的內容
        if "content" in result:
            for item in result["content"]:
                if item.get("type") == "text":
                    try:
                        return json.loads(item["text"])
                    except json.JSONDecodeError:
                        return item["text"]
        
        return result

    async def list_tools(self) -> list:
        """列出可用工具"""
        result = await self._send_request("tools/list", {})
        return result.get("tools", [])


# 全域 MCP Client 實例（懶載入）
_mcp_client: MCPClient | None = None


async def get_mcp_client() -> MCPClient:
    """取得或建立 MCP Client"""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPClient()
        await _mcp_client.start()
    return _mcp_client


async def execute_tool(name: str, arguments: dict) -> Any:
    """執行 MCP 工具（供 LLM Client 使用）"""
    client = await get_mcp_client()
    return await client.call_tool(name, arguments)
