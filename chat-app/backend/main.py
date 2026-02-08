"""
FastAPI 後端主程式
提供 Chat API 端點
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from llm_client import chat_completion_with_tools
from ado_client import execute_tool, get_ado_client

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """應用程式生命週期管理"""
    # 啟動時初始化 ADO Client
    try:
        get_ado_client()
        print("✅ ADO Client initialized")
    except Exception as e:
        print(f"⚠️  ADO Client initialization failed: {e}")
        print("   Make sure ADO_PAT and ADO_ORG are set in .env")

    yield


app = FastAPI(
    title="AI DevOps 助手",
    description="基於 Azure DevOps MCP 的自然語言 DevOps 操作助手",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]


@app.get("/")
async def root():
    """健康檢查"""
    return {"status": "ok", "service": "AI DevOps 助手"}


@app.get("/api/tools")
async def list_tools():
    """列出可用的工具"""
    tools = [
        # 查詢類
        {"name": "list_projects", "description": "列出 Azure DevOps 組織中的所有專案"},
        {"name": "list_repos", "description": "列出指定專案中的所有 Git 儲存庫"},
        {"name": "list_pull_requests", "description": "列出 Pull Requests"},
        {"name": "get_pull_request", "description": "取得單一 PR 詳情（含審核者）"},
        {"name": "list_branches", "description": "列出儲存庫的分支"},
        {"name": "get_work_item", "description": "取得單一工作項目的詳細資訊"},
        {"name": "search_work_items", "description": "搜尋工作項目"},
        {"name": "list_builds", "description": "列出專案的建置記錄"},
        {"name": "list_pipelines", "description": "列出 CI/CD 管線"},
        {"name": "get_pipeline_runs", "description": "取得管線執行記錄"},
        {"name": "search_code", "description": "在程式碼中搜尋關鍵字"},
        {"name": "list_teams", "description": "列出專案團隊"},
        {"name": "list_iterations", "description": "列出迭代/衝刺 (Sprint)"},
        # 操作類
        {"name": "create_work_item", "description": "建立工作項目（Task、Bug、User Story）"},
        {"name": "update_work_item", "description": "更新工作項目欄位"},
    ]
    return {"tools": tools}


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    聊天 API（串流回應）

    使用 Server-Sent Events (SSE) 格式回傳：
    - type: content - LLM 生成的文字片段
    - type: tool_call - 正在呼叫的工具
    - type: tool_result - 工具執行結果
    - type: done - 完成
    """
    messages = [{"role": m.role, "content": m.content} for m in request.messages]

    async def generate():
        async for chunk in chat_completion_with_tools(messages, execute_tool):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )
