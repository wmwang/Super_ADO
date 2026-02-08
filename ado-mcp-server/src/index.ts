#!/usr/bin/env node
/**
 * Azure DevOps MCP Server
 * 使用 PAT 認證的 MCP Server 實作
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
    CallToolRequestSchema,
    ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import dotenv from "dotenv";
import path from "path";
import { fileURLToPath } from "url";

// 載入環境變數（從專案根目錄）
const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.resolve(__dirname, "../../.env") });

import { createConnection, getConfigFromEnv } from "./auth/index.js";
import { AdoService } from "./services/index.js";
import {
    toolSchemas,
    createToolHandlers,
    ListReposInput,
    ListPullRequestsInput,
    GetWorkItemInput,
    ListBuildsInput,
    SearchCodeInput,
} from "./tools/index.js";

async function main() {
    // 初始化 Azure DevOps 連線
    const config = getConfigFromEnv();
    const connection = createConnection(config);
    const adoService = new AdoService(connection);
    const toolHandlers = createToolHandlers(adoService);

    // 建立 MCP Server
    const server = new Server(
        {
            name: "ado-mcp-server",
            version: "1.0.0",
        },
        {
            capabilities: {
                tools: {},
            },
        }
    );

    // 註冊 tools/list handler
    server.setRequestHandler(ListToolsRequestSchema, async () => {
        return {
            tools: Object.values(toolSchemas),
        };
    });

    // 註冊 tools/call handler
    server.setRequestHandler(CallToolRequestSchema, async (request) => {
        const { name, arguments: args } = request.params;

        try {
            switch (name) {
                case "list_projects":
                    return await toolHandlers.list_projects();

                case "list_repos": {
                    const parsed = ListReposInput.parse(args);
                    return await toolHandlers.list_repos(parsed);
                }

                case "list_pull_requests": {
                    const parsed = ListPullRequestsInput.parse(args);
                    return await toolHandlers.list_pull_requests(parsed);
                }

                case "get_work_item": {
                    const parsed = GetWorkItemInput.parse(args);
                    return await toolHandlers.get_work_item(parsed);
                }

                case "list_builds": {
                    const parsed = ListBuildsInput.parse(args);
                    return await toolHandlers.list_builds(parsed);
                }

                case "search_code": {
                    const parsed = SearchCodeInput.parse(args);
                    return await toolHandlers.search_code(parsed);
                }

                default:
                    return {
                        content: [
                            {
                                type: "text" as const,
                                text: `Unknown tool: ${name}`,
                            },
                        ],
                        isError: true,
                    };
            }
        } catch (error) {
            return {
                content: [
                    {
                        type: "text" as const,
                        text: `Error: ${error instanceof Error ? error.message : "Unknown error"}`,
                    },
                ],
                isError: true,
            };
        }
    });

    // 啟動伺服器
    const transport = new StdioServerTransport();
    await server.connect(transport);

    console.error("Azure DevOps MCP Server started (PAT auth)");
}

main().catch((error) => {
    console.error("Fatal error:", error);
    process.exit(1);
});
