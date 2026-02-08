/**
 * Azure DevOps API 服務封裝
 */

import type { WebApi } from "azure-devops-node-api";
import type { TeamProjectReference } from "azure-devops-node-api/interfaces/CoreInterfaces.js";
import type { GitRepository, GitPullRequest } from "azure-devops-node-api/interfaces/GitInterfaces.js";
import type { Build } from "azure-devops-node-api/interfaces/BuildInterfaces.js";
import type { WorkItem } from "azure-devops-node-api/interfaces/WorkItemTrackingInterfaces.js";

export class AdoService {
    private connection: WebApi;

    constructor(connection: WebApi) {
        this.connection = connection;
    }

    /**
     * 列出所有專案
     */
    async listProjects(): Promise<TeamProjectReference[]> {
        const coreApi = await this.connection.getCoreApi();
        const projects = await coreApi.getProjects();
        return projects;
    }

    /**
     * 列出專案中的儲存庫
     */
    async listRepos(project: string): Promise<GitRepository[]> {
        const gitApi = await this.connection.getGitApi();
        const repos = await gitApi.getRepositories(project);
        return repos;
    }

    /**
     * 列出 Pull Requests
     */
    async listPullRequests(
        project: string,
        repositoryId?: string,
        status?: "active" | "completed" | "abandoned" | "all"
    ): Promise<GitPullRequest[]> {
        const gitApi = await this.connection.getGitApi();

        const statusMap: Record<string, number> = {
            active: 1,
            abandoned: 2,
            completed: 3,
            all: 4,
        };

        const searchCriteria = {
            status: status ? statusMap[status] : statusMap.active,
        };

        if (repositoryId) {
            return await gitApi.getPullRequests(repositoryId, searchCriteria, project);
        }

        // 如果沒指定 repo，列出所有 repo 的 PR
        const repos = await this.listRepos(project);
        const allPRs: GitPullRequest[] = [];

        for (const repo of repos) {
            if (repo.id) {
                try {
                    const prs = await gitApi.getPullRequests(repo.id, searchCriteria, project);
                    allPRs.push(...prs);
                } catch {
                    // 某些 repo 可能沒有權限，忽略錯誤
                }
            }
        }

        return allPRs;
    }

    /**
     * 取得工作項目
     */
    async getWorkItem(id: number, project?: string): Promise<WorkItem | null> {
        const witApi = await this.connection.getWorkItemTrackingApi();
        try {
            const workItem = await witApi.getWorkItem(id, undefined, undefined, undefined, project);
            return workItem;
        } catch {
            return null;
        }
    }

    /**
     * 列出建置
     */
    async listBuilds(
        project: string,
        top: number = 10,
        definitionId?: number
    ): Promise<Build[]> {
        const buildApi = await this.connection.getBuildApi();
        const builds = await buildApi.getBuilds(
            project,
            definitionId ? [definitionId] : undefined,
            undefined,
            undefined,
            undefined,
            undefined,
            undefined,
            undefined,
            undefined,
            undefined,
            undefined,
            undefined,
            top
        );
        return builds;
    }

    /**
     * 搜尋程式碼
     */
    async searchCode(
        searchText: string,
        project?: string,
        top: number = 10
    ): Promise<unknown> {
        // 注意：Code Search 需要使用 Search API，這裡使用簡化版本
        // 完整版需要額外的 API 端點
        const searchUrl = `https://almsearch.dev.azure.com/${process.env.ADO_ORG}/${project || "_"}/_apis/search/codesearchresults?api-version=7.0`;

        const response = await fetch(searchUrl, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                Authorization: `Basic ${Buffer.from(`:${process.env.ADO_PAT}`).toString("base64")}`,
            },
            body: JSON.stringify({
                searchText,
                $top: top,
                filters: project
                    ? { Project: [project] }
                    : undefined,
            }),
        });

        if (!response.ok) {
            throw new Error(`Search failed: ${response.statusText}`);
        }

        return await response.json();
    }
}
