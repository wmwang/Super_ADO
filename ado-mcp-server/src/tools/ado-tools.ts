/**
 * MCP Tools 定義
 * 提供 6 個初期工具給 LLM 調用
 */

import { z } from "zod";
import type { AdoService } from "../services/ado-service.js";

// Tool Schema 定義
export const toolSchemas = {
    list_projects: {
        name: "list_projects",
        description: "列出 Azure DevOps 組織中的所有專案",
        inputSchema: {
            type: "object" as const,
            properties: {},
            required: [],
        },
    },

    list_repos: {
        name: "list_repos",
        description: "列出指定專案中的所有 Git 儲存庫",
        inputSchema: {
            type: "object" as const,
            properties: {
                project: {
                    type: "string",
                    description: "專案名稱或 ID",
                },
            },
            required: ["project"],
        },
    },

    list_pull_requests: {
        name: "list_pull_requests",
        description: "列出 Pull Requests，可依專案、儲存庫及狀態篩選",
        inputSchema: {
            type: "object" as const,
            properties: {
                project: {
                    type: "string",
                    description: "專案名稱或 ID",
                },
                repositoryId: {
                    type: "string",
                    description: "(選填) 儲存庫 ID，不指定則列出專案內所有 PR",
                },
                status: {
                    type: "string",
                    enum: ["active", "completed", "abandoned", "all"],
                    description: "(選填) PR 狀態，預設為 active",
                },
            },
            required: ["project"],
        },
    },

    get_work_item: {
        name: "get_work_item",
        description: "取得單一工作項目的詳細資訊",
        inputSchema: {
            type: "object" as const,
            properties: {
                id: {
                    type: "number",
                    description: "工作項目 ID",
                },
                project: {
                    type: "string",
                    description: "(選填) 專案名稱",
                },
            },
            required: ["id"],
        },
    },

    list_builds: {
        name: "list_builds",
        description: "列出專案的建置記錄",
        inputSchema: {
            type: "object" as const,
            properties: {
                project: {
                    type: "string",
                    description: "專案名稱或 ID",
                },
                top: {
                    type: "number",
                    description: "(選填) 回傳筆數，預設 10",
                },
                definitionId: {
                    type: "number",
                    description: "(選填) 建置定義 ID",
                },
            },
            required: ["project"],
        },
    },

    search_code: {
        name: "search_code",
        description: "在程式碼中搜尋關鍵字",
        inputSchema: {
            type: "object" as const,
            properties: {
                searchText: {
                    type: "string",
                    description: "搜尋關鍵字",
                },
                project: {
                    type: "string",
                    description: "(選填) 專案名稱，不指定則搜尋全組織",
                },
                top: {
                    type: "number",
                    description: "(選填) 回傳筆數，預設 10",
                },
            },
            required: ["searchText"],
        },
    },
};

// Zod 驗證 Schema
export const ListReposInput = z.object({
    project: z.string(),
});

export const ListPullRequestsInput = z.object({
    project: z.string(),
    repositoryId: z.string().optional(),
    status: z.enum(["active", "completed", "abandoned", "all"]).optional(),
});

export const GetWorkItemInput = z.object({
    id: z.number(),
    project: z.string().optional(),
});

export const ListBuildsInput = z.object({
    project: z.string(),
    top: z.number().optional(),
    definitionId: z.number().optional(),
});

export const SearchCodeInput = z.object({
    searchText: z.string(),
    project: z.string().optional(),
    top: z.number().optional(),
});

/**
 * Tool Handler 工廠
 */
export function createToolHandlers(adoService: AdoService) {
    return {
        list_projects: async () => {
            const projects = await adoService.listProjects();
            return {
                content: [
                    {
                        type: "text" as const,
                        text: JSON.stringify(
                            projects.map((p) => ({
                                id: p.id,
                                name: p.name,
                                description: p.description,
                                state: p.state,
                            })),
                            null,
                            2
                        ),
                    },
                ],
            };
        },

        list_repos: async (args: z.infer<typeof ListReposInput>) => {
            const repos = await adoService.listRepos(args.project);
            return {
                content: [
                    {
                        type: "text" as const,
                        text: JSON.stringify(
                            repos.map((r) => ({
                                id: r.id,
                                name: r.name,
                                defaultBranch: r.defaultBranch,
                                webUrl: r.webUrl,
                            })),
                            null,
                            2
                        ),
                    },
                ],
            };
        },

        list_pull_requests: async (args: z.infer<typeof ListPullRequestsInput>) => {
            const prs = await adoService.listPullRequests(
                args.project,
                args.repositoryId,
                args.status
            );
            return {
                content: [
                    {
                        type: "text" as const,
                        text: JSON.stringify(
                            prs.map((pr) => ({
                                id: pr.pullRequestId,
                                title: pr.title,
                                status: pr.status,
                                createdBy: pr.createdBy?.displayName,
                                sourceRefName: pr.sourceRefName,
                                targetRefName: pr.targetRefName,
                                creationDate: pr.creationDate,
                            })),
                            null,
                            2
                        ),
                    },
                ],
            };
        },

        get_work_item: async (args: z.infer<typeof GetWorkItemInput>) => {
            const workItem = await adoService.getWorkItem(args.id, args.project);
            if (!workItem) {
                return {
                    content: [
                        {
                            type: "text" as const,
                            text: `Work item ${args.id} not found`,
                        },
                    ],
                    isError: true,
                };
            }
            return {
                content: [
                    {
                        type: "text" as const,
                        text: JSON.stringify(
                            {
                                id: workItem.id,
                                rev: workItem.rev,
                                fields: workItem.fields,
                                url: workItem.url,
                            },
                            null,
                            2
                        ),
                    },
                ],
            };
        },

        list_builds: async (args: z.infer<typeof ListBuildsInput>) => {
            const builds = await adoService.listBuilds(
                args.project,
                args.top,
                args.definitionId
            );
            return {
                content: [
                    {
                        type: "text" as const,
                        text: JSON.stringify(
                            builds.map((b) => ({
                                id: b.id,
                                buildNumber: b.buildNumber,
                                status: b.status,
                                result: b.result,
                                sourceBranch: b.sourceBranch,
                                startTime: b.startTime,
                                finishTime: b.finishTime,
                                definition: b.definition?.name,
                            })),
                            null,
                            2
                        ),
                    },
                ],
            };
        },

        search_code: async (args: z.infer<typeof SearchCodeInput>) => {
            try {
                const results = await adoService.searchCode(
                    args.searchText,
                    args.project,
                    args.top
                );
                return {
                    content: [
                        {
                            type: "text" as const,
                            text: JSON.stringify(results, null, 2),
                        },
                    ],
                };
            } catch (error) {
                return {
                    content: [
                        {
                            type: "text" as const,
                            text: `Search failed: ${error instanceof Error ? error.message : "Unknown error"}`,
                        },
                    ],
                    isError: true,
                };
            }
        },
    };
}
