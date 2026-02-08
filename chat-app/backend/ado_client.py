"""
Azure DevOps API Client
直接呼叫 Azure DevOps REST API（不透過 MCP）
"""

import os
import base64
from typing import Any
import httpx
from dotenv import load_dotenv

# 載入環境變數（從專案根目錄）
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../.env"))


class AdoClient:
    """Azure DevOps API Client"""

    def __init__(self):
        self.pat = os.getenv("ADO_PAT")
        self.org = os.getenv("ADO_ORG")

        if not self.pat or not self.org:
            raise ValueError("ADO_PAT and ADO_ORG environment variables are required")

        self.base_url = f"https://dev.azure.com/{self.org}"
        self.auth_header = self._get_auth_header()

    def _get_auth_header(self) -> dict:
        """建立 Basic Auth Header"""
        credentials = base64.b64encode(f":{self.pat}".encode()).decode()
        return {"Authorization": f"Basic {credentials}"}

    async def _request(self, method: str, url: str, **kwargs) -> Any:
        """發送 HTTP 請求"""
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method,
                url,
                headers={**self.auth_header, "Content-Type": "application/json"},
                **kwargs,
            )
            response.raise_for_status()
            return response.json()

    async def list_projects(self) -> list:
        """列出所有專案"""
        url = f"{self.base_url}/_apis/projects?api-version=7.0"
        data = await self._request("GET", url)
        return [
            {
                "id": p.get("id"),
                "name": p.get("name"),
                "description": p.get("description"),
                "state": p.get("state"),
            }
            for p in data.get("value", [])
        ]

    async def list_repos(self, project: str) -> list:
        """列出儲存庫"""
        url = f"{self.base_url}/{project}/_apis/git/repositories?api-version=7.0"
        data = await self._request("GET", url)
        return [
            {
                "id": r.get("id"),
                "name": r.get("name"),
                "defaultBranch": r.get("defaultBranch"),
                "webUrl": r.get("webUrl"),
            }
            for r in data.get("value", [])
        ]

    async def list_pull_requests(
        self, project: str, repository_id: str = None, status: str = "active"
    ) -> list:
        """列出 Pull Requests"""
        status_map = {"active": "active", "completed": "completed", "abandoned": "abandoned", "all": "all"}
        search_status = status_map.get(status, "active")

        if repository_id:
            url = f"{self.base_url}/{project}/_apis/git/repositories/{repository_id}/pullrequests?searchCriteria.status={search_status}&api-version=7.0"
        else:
            url = f"{self.base_url}/{project}/_apis/git/pullrequests?searchCriteria.status={search_status}&api-version=7.0"

        data = await self._request("GET", url)
        return [
            {
                "id": pr.get("pullRequestId"),
                "title": pr.get("title"),
                "status": pr.get("status"),
                "createdBy": pr.get("createdBy", {}).get("displayName"),
                "sourceRefName": pr.get("sourceRefName"),
                "targetRefName": pr.get("targetRefName"),
                "creationDate": pr.get("creationDate"),
            }
            for pr in data.get("value", [])
        ]

    async def get_work_item(self, work_item_id: int, project: str = None) -> dict:
        """取得工作項目"""
        if project:
            url = f"{self.base_url}/{project}/_apis/wit/workitems/{work_item_id}?api-version=7.0"
        else:
            url = f"{self.base_url}/_apis/wit/workitems/{work_item_id}?api-version=7.0"

        data = await self._request("GET", url)
        return {
            "id": data.get("id"),
            "rev": data.get("rev"),
            "fields": data.get("fields"),
            "url": data.get("url"),
        }

    async def list_builds(
        self, project: str, top: int = 10, definition_id: int = None
    ) -> list:
        """列出建置"""
        url = f"{self.base_url}/{project}/_apis/build/builds?$top={top}&api-version=7.0"
        if definition_id:
            url += f"&definitions={definition_id}"

        data = await self._request("GET", url)
        return [
            {
                "id": b.get("id"),
                "buildNumber": b.get("buildNumber"),
                "status": b.get("status"),
                "result": b.get("result"),
                "sourceBranch": b.get("sourceBranch"),
                "startTime": b.get("startTime"),
                "finishTime": b.get("finishTime"),
                "definition": b.get("definition", {}).get("name"),
            }
            for b in data.get("value", [])
        ]

    async def search_code(
        self, search_text: str, project: str = None, top: int = 10
    ) -> dict:
        """搜尋程式碼"""
        # Azure DevOps Search API 需要在 URL 中包含專案
        if project:
            search_url = f"https://almsearch.dev.azure.com/{self.org}/{project}/_apis/search/codesearchresults?api-version=7.0"
        else:
            search_url = f"https://almsearch.dev.azure.com/{self.org}/_apis/search/codesearchresults?api-version=7.0"

        body = {
            "searchText": search_text,
            "$top": top,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                search_url,
                headers={**self.auth_header, "Content-Type": "application/json"},
                json=body,
            )
            response.raise_for_status()
            data = response.json()

        # 格式化結果
        results = []
        for item in data.get("results", []):
            results.append({
                "fileName": item.get("fileName"),
                "path": item.get("path"),
                "project": item.get("project", {}).get("name"),
                "repository": item.get("repository", {}).get("name"),
                "matches": [m.get("content") for m in item.get("matches", {}).get("content", [])][:3],
            })
        return {"count": data.get("count", 0), "results": results}

    # ========== 新增工具 ==========

    async def search_work_items(
        self, search_text: str, project: str = None, top: int = 20
    ) -> list:
        """搜尋工作項目"""
        # Azure DevOps Search API 需要在 URL 中包含專案
        if project:
            search_url = f"https://almsearch.dev.azure.com/{self.org}/{project}/_apis/search/workitemsearchresults?api-version=7.0"
        else:
            search_url = f"https://almsearch.dev.azure.com/{self.org}/_apis/search/workitemsearchresults?api-version=7.0"

        body = {
            "searchText": search_text,
            "$top": top,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                search_url,
                headers={**self.auth_header, "Content-Type": "application/json"},
                json=body,
            )
            response.raise_for_status()
            data = response.json()

        return [
            {
                "id": wi.get("fields", {}).get("system.id"),
                "title": wi.get("fields", {}).get("system.title"),
                "state": wi.get("fields", {}).get("system.state"),
                "workItemType": wi.get("fields", {}).get("system.workitemtype"),
                "assignedTo": wi.get("fields", {}).get("system.assignedto"),
                "project": wi.get("project", {}).get("name"),
            }
            for wi in data.get("results", [])
        ]

    async def list_pipelines(self, project: str, top: int = 20) -> list:
        """列出 Pipelines"""
        url = f"{self.base_url}/{project}/_apis/pipelines?$top={top}&api-version=7.0"
        data = await self._request("GET", url)
        return [
            {
                "id": p.get("id"),
                "name": p.get("name"),
                "folder": p.get("folder"),
                "url": p.get("url"),
            }
            for p in data.get("value", [])
        ]

    async def get_pipeline_runs(
        self, project: str, pipeline_id: int, top: int = 10
    ) -> list:
        """取得 Pipeline 執行記錄"""
        url = f"{self.base_url}/{project}/_apis/pipelines/{pipeline_id}/runs?$top={top}&api-version=7.0"
        data = await self._request("GET", url)
        return [
            {
                "id": r.get("id"),
                "name": r.get("name"),
                "state": r.get("state"),
                "result": r.get("result"),
                "createdDate": r.get("createdDate"),
                "finishedDate": r.get("finishedDate"),
            }
            for r in data.get("value", [])
        ]

    async def get_pull_request(
        self, project: str, repository_id: str, pull_request_id: int
    ) -> dict:
        """取得 PR 詳情"""
        url = f"{self.base_url}/{project}/_apis/git/repositories/{repository_id}/pullrequests/{pull_request_id}?api-version=7.0"
        data = await self._request("GET", url)
        return {
            "id": data.get("pullRequestId"),
            "title": data.get("title"),
            "description": data.get("description"),
            "status": data.get("status"),
            "createdBy": data.get("createdBy", {}).get("displayName"),
            "creationDate": data.get("creationDate"),
            "sourceRefName": data.get("sourceRefName"),
            "targetRefName": data.get("targetRefName"),
            "mergeStatus": data.get("mergeStatus"),
            "isDraft": data.get("isDraft"),
            "reviewers": [
                {"name": r.get("displayName"), "vote": r.get("vote")}
                for r in data.get("reviewers", [])
            ],
        }

    async def list_branches(self, project: str, repository_id: str, top: int = 50) -> list:
        """列出分支"""
        url = f"{self.base_url}/{project}/_apis/git/repositories/{repository_id}/refs?filter=heads/&$top={top}&api-version=7.0"
        data = await self._request("GET", url)
        return [
            {
                "name": b.get("name", "").replace("refs/heads/", ""),
                "objectId": b.get("objectId"),
            }
            for b in data.get("value", [])
        ]

    async def create_work_item(
        self, project: str, work_item_type: str, title: str, description: str = None
    ) -> dict:
        """建立工作項目"""
        url = f"{self.base_url}/{project}/_apis/wit/workitems/${work_item_type}?api-version=7.0"

        operations = [
            {"op": "add", "path": "/fields/System.Title", "value": title}
        ]
        if description:
            operations.append(
                {"op": "add", "path": "/fields/System.Description", "value": description}
            )

        async with httpx.AsyncClient() as client:
            response = await client.patch(
                url,
                headers={
                    **self.auth_header,
                    "Content-Type": "application/json-patch+json",
                },
                json=operations,
            )
            response.raise_for_status()
            data = response.json()

        return {
            "id": data.get("id"),
            "url": data.get("url"),
            "fields": data.get("fields"),
        }

    async def update_work_item(
        self, work_item_id: int, updates: list[dict]
    ) -> dict:
        """更新工作項目 (updates: [{"field": "System.State", "value": "Active"}])"""
        url = f"{self.base_url}/_apis/wit/workitems/{work_item_id}?api-version=7.0"

        operations = [
            {"op": "add", "path": f"/fields/{u['field']}", "value": u["value"]}
            for u in updates
        ]

        async with httpx.AsyncClient() as client:
            response = await client.patch(
                url,
                headers={
                    **self.auth_header,
                    "Content-Type": "application/json-patch+json",
                },
                json=operations,
            )
            response.raise_for_status()
            data = response.json()

        return {
            "id": data.get("id"),
            "rev": data.get("rev"),
            "fields": data.get("fields"),
        }

    async def list_teams(self, project: str) -> list:
        """列出專案團隊"""
        url = f"{self.base_url}/_apis/projects/{project}/teams?api-version=7.0"
        data = await self._request("GET", url)
        return [
            {
                "id": t.get("id"),
                "name": t.get("name"),
                "description": t.get("description"),
            }
            for t in data.get("value", [])
        ]

    async def list_iterations(self, project: str, team: str) -> list:
        """列出迭代/衝刺"""
        url = f"{self.base_url}/{project}/{team}/_apis/work/teamsettings/iterations?api-version=7.0"
        data = await self._request("GET", url)
        return [
            {
                "id": i.get("id"),
                "name": i.get("name"),
                "path": i.get("path"),
                "startDate": i.get("attributes", {}).get("startDate"),
                "finishDate": i.get("attributes", {}).get("finishDate"),
                "timeFrame": i.get("attributes", {}).get("timeFrame"),
            }
            for i in data.get("value", [])
        ]


# 全域實例
_ado_client: AdoClient | None = None


def get_ado_client() -> AdoClient:
    """取得 ADO Client 實例"""
    global _ado_client
    if _ado_client is None:
        _ado_client = AdoClient()
    return _ado_client


async def execute_tool(name: str, arguments: dict) -> Any:
    """執行工具（供 LLM Client 使用）"""
    client = get_ado_client()

    match name:
        case "list_projects":
            return await client.list_projects()
        case "list_repos":
            return await client.list_repos(arguments.get("project"))
        case "list_pull_requests":
            return await client.list_pull_requests(
                arguments.get("project"),
                arguments.get("repositoryId"),
                arguments.get("status", "active"),
            )
        case "get_work_item":
            return await client.get_work_item(
                arguments.get("id"),
                arguments.get("project"),
            )
        case "list_builds":
            return await client.list_builds(
                arguments.get("project"),
                arguments.get("top", 10),
                arguments.get("definitionId"),
            )
        case "search_code":
            return await client.search_code(
                arguments.get("searchText"),
                arguments.get("project"),
                arguments.get("top", 10),
            )
        # ========== 新增工具 ==========
        case "search_work_items":
            return await client.search_work_items(
                arguments.get("searchText"),
                arguments.get("project"),
                arguments.get("top", 20),
            )
        case "list_pipelines":
            return await client.list_pipelines(
                arguments.get("project"),
                arguments.get("top", 20),
            )
        case "get_pipeline_runs":
            return await client.get_pipeline_runs(
                arguments.get("project"),
                arguments.get("pipelineId"),
                arguments.get("top", 10),
            )
        case "get_pull_request":
            return await client.get_pull_request(
                arguments.get("project"),
                arguments.get("repositoryId"),
                arguments.get("pullRequestId"),
            )
        case "list_branches":
            return await client.list_branches(
                arguments.get("project"),
                arguments.get("repositoryId"),
                arguments.get("top", 50),
            )
        case "create_work_item":
            return await client.create_work_item(
                arguments.get("project"),
                arguments.get("workItemType"),
                arguments.get("title"),
                arguments.get("description"),
            )
        case "update_work_item":
            return await client.update_work_item(
                arguments.get("id"),
                arguments.get("updates"),
            )
        case "list_teams":
            return await client.list_teams(arguments.get("project"))
        case "list_iterations":
            return await client.list_iterations(
                arguments.get("project"),
                arguments.get("team"),
            )
        case _:
            raise ValueError(f"Unknown tool: {name}")

