"""
OpenAI LLM Client
使用官方 SDK，支援 Function Calling 和 Streaming
"""

import os
import json
from typing import Generator, AsyncGenerator
from openai import OpenAI, AsyncOpenAI
from dotenv import load_dotenv

# 載入環境變數（從專案根目錄）
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../.env"))


def get_openai_client() -> OpenAI:
    """建立 OpenAI 同步客戶端"""
    base_url = os.getenv("OPENAI_BASE_URL")
    if base_url:
        return OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=base_url)
    else:
        return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def get_async_openai_client() -> AsyncOpenAI:
    """建立 OpenAI 非同步客戶端"""
    base_url = os.getenv("OPENAI_BASE_URL")
    if base_url:
        return AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url=base_url)
    else:
        return AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def get_model() -> str:
    """取得使用的模型名稱"""
    return os.getenv("OPENAI_MODEL", "gpt-4o")


# 定義可用的 ADO 工具 (與 MCP Server 對應)
ADO_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_projects",
            "description": "列出 Azure DevOps 組織中的所有專案",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_repos",
            "description": "列出指定專案中的所有 Git 儲存庫",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                },
                "required": ["project"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_pull_requests",
            "description": "列出 Pull Requests，可依專案、儲存庫及狀態篩選",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "repositoryId": {
                        "type": "string",
                        "description": "(選填) 儲存庫 ID",
                    },
                    "status": {
                        "type": "string",
                        "enum": ["active", "completed", "abandoned", "all"],
                        "description": "(選填) PR 狀態，預設為 active",
                    },
                },
                "required": ["project"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_work_item",
            "description": "取得單一工作項目的詳細資訊",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "工作項目 ID",
                    },
                    "project": {
                        "type": "string",
                        "description": "(選填) 專案名稱",
                    },
                },
                "required": ["id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_builds",
            "description": "列出專案的建置記錄",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "top": {
                        "type": "integer",
                        "description": "(選填) 回傳筆數，預設 10",
                    },
                    "definitionId": {
                        "type": "integer",
                        "description": "(選填) 建置定義 ID",
                    },
                },
                "required": ["project"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_code",
            "description": "在程式碼中搜尋關鍵字",
            "parameters": {
                "type": "object",
                "properties": {
                    "searchText": {
                        "type": "string",
                        "description": "搜尋關鍵字",
                    },
                    "project": {
                        "type": "string",
                        "description": "(選填) 專案名稱",
                    },
                    "top": {
                        "type": "integer",
                        "description": "(選填) 回傳筆數，預設 10",
                    },
                },
                "required": ["searchText"],
            },
        },
    },
    # ========== 新增工具 ==========
    {
        "type": "function",
        "function": {
            "name": "search_work_items",
            "description": "搜尋工作項目（Bug、Task、User Story 等）",
            "parameters": {
                "type": "object",
                "properties": {
                    "searchText": {
                        "type": "string",
                        "description": "搜尋關鍵字",
                    },
                    "project": {
                        "type": "string",
                        "description": "(選填) 專案名稱",
                    },
                    "top": {
                        "type": "integer",
                        "description": "(選填) 回傳筆數，預設 20",
                    },
                },
                "required": ["searchText"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_pipelines",
            "description": "列出專案中的 Pipelines（CI/CD 管線）",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "top": {
                        "type": "integer",
                        "description": "(選填) 回傳筆數，預設 20",
                    },
                },
                "required": ["project"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_pipeline_runs",
            "description": "取得 Pipeline 的執行記錄",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "pipelineId": {
                        "type": "integer",
                        "description": "Pipeline ID",
                    },
                    "top": {
                        "type": "integer",
                        "description": "(選填) 回傳筆數，預設 10",
                    },
                },
                "required": ["project", "pipelineId"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_pull_request",
            "description": "取得單一 Pull Request 的詳細資訊（含審核者）",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "repositoryId": {
                        "type": "string",
                        "description": "儲存庫 ID 或名稱",
                    },
                    "pullRequestId": {
                        "type": "integer",
                        "description": "Pull Request ID",
                    },
                },
                "required": ["project", "repositoryId", "pullRequestId"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_branches",
            "description": "列出儲存庫的分支",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "repositoryId": {
                        "type": "string",
                        "description": "儲存庫 ID 或名稱",
                    },
                    "top": {
                        "type": "integer",
                        "description": "(選填) 回傳筆數，預設 50",
                    },
                },
                "required": ["project", "repositoryId"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_work_item",
            "description": "建立新的工作項目",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "workItemType": {
                        "type": "string",
                        "description": "工作項目類型，例如 Task、Bug、User Story",
                    },
                    "title": {
                        "type": "string",
                        "description": "標題",
                    },
                    "description": {
                        "type": "string",
                        "description": "(選填) 描述",
                    },
                },
                "required": ["project", "workItemType", "title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_work_item",
            "description": "更新工作項目的欄位",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "工作項目 ID",
                    },
                    "updates": {
                        "type": "array",
                        "description": "要更新的欄位列表",
                        "items": {
                            "type": "object",
                            "properties": {
                                "field": {
                                    "type": "string",
                                    "description": "欄位名稱，如 System.State、System.AssignedTo",
                                },
                                "value": {
                                    "type": "string",
                                    "description": "新值",
                                },
                            },
                            "required": ["field", "value"],
                        },
                    },
                },
                "required": ["id", "updates"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_teams",
            "description": "列出專案中的團隊",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                },
                "required": ["project"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_iterations",
            "description": "列出團隊的迭代/衝刺 (Sprint)",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "專案名稱或 ID",
                    },
                    "team": {
                        "type": "string",
                        "description": "團隊名稱",
                    },
                },
                "required": ["project", "team"],
            },
        },
    },
]


SYSTEM_PROMPT = """你是一個 Azure DevOps 助手，可以幫助使用者查詢和操作 Azure DevOps 資源。

你可以使用以下工具：
【查詢類】
- list_projects: 列出所有專案
- list_repos: 列出專案中的儲存庫
- list_pull_requests: 列出 Pull Requests
- get_pull_request: 取得單一 PR 詳情（含審核者）
- list_branches: 列出儲存庫的分支
- get_work_item: 取得工作項目詳情
- search_work_items: 搜尋工作項目
- list_builds: 列出建置記錄
- list_pipelines: 列出 CI/CD 管線
- get_pipeline_runs: 取得管線執行記錄
- search_code: 搜尋程式碼
- list_teams: 列出專案團隊
- list_iterations: 列出迭代/衝刺

【操作類】
- create_work_item: 建立工作項目（Task、Bug、User Story）
- update_work_item: 更新工作項目欄位

請用繁體中文回覆使用者。當使用者詢問 Azure DevOps 相關問題時，請適當呼叫工具來獲取資訊。
回覆時請簡潔明瞭，使用 Markdown 格式來呈現資料。"""


async def chat_completion_with_tools(
    messages: list[dict],
    execute_tool_func,
) -> AsyncGenerator[str, None]:
    """
    使用 Function Calling 進行對話，支援串流

    Args:
        messages: 對話歷史
        execute_tool_func: 執行工具的回調函數
    """
    client = get_async_openai_client()
    model = get_model()

    # 加入系統提示
    full_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    while True:
        # 呼叫 LLM
        response = await client.chat.completions.create(
            model=model,
            messages=full_messages,
            tools=ADO_TOOLS,
            tool_choice="auto",
            stream=True,
        )

        # 收集串流回應
        collected_content = ""
        collected_tool_calls = []
        current_tool_call = None

        async for chunk in response:
            delta = chunk.choices[0].delta

            # 處理文字內容
            if delta.content:
                collected_content += delta.content
                yield f"data: {json.dumps({'type': 'content', 'content': delta.content})}\n\n"

            # 處理工具呼叫
            if delta.tool_calls:
                for tool_call in delta.tool_calls:
                    if tool_call.index is not None:
                        # 新的工具呼叫
                        while len(collected_tool_calls) <= tool_call.index:
                            collected_tool_calls.append({
                                "id": "",
                                "type": "function",
                                "function": {"name": "", "arguments": ""},
                            })
                        current_tool_call = collected_tool_calls[tool_call.index]

                    if tool_call.id:
                        current_tool_call["id"] = tool_call.id
                    if tool_call.function:
                        if tool_call.function.name:
                            current_tool_call["function"]["name"] = tool_call.function.name
                        if tool_call.function.arguments:
                            current_tool_call["function"]["arguments"] += tool_call.function.arguments

        # 檢查是否需要執行工具
        if collected_tool_calls:
            # 通知前端正在執行工具
            for tool_call in collected_tool_calls:
                tool_name = tool_call["function"]["name"]
                tool_args = tool_call["function"]["arguments"]

                yield f"data: {json.dumps({'type': 'tool_call', 'name': tool_name, 'arguments': tool_args})}\n\n"

                # 執行工具
                try:
                    args = json.loads(tool_args) if tool_args else {}
                    result = await execute_tool_func(tool_name, args)
                    tool_result = json.dumps(result, ensure_ascii=False)
                except Exception as e:
                    tool_result = json.dumps({"error": str(e)}, ensure_ascii=False)

                yield f"data: {json.dumps({'type': 'tool_result', 'name': tool_name, 'result': tool_result[:500]})}\n\n"

                # 將工具結果加入對話
                full_messages.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [tool_call],
                })
                full_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": tool_result,
                })

            # 繼續對話（讓 LLM 根據工具結果生成回應）
            continue
        else:
            # 沒有工具呼叫，結束
            break

    yield f"data: {json.dumps({'type': 'done'})}\n\n"
