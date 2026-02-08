/**
 * Azure DevOps PAT 認證模組
 * 使用 Personal Access Token 進行 API 驗證
 */

import * as azdev from "azure-devops-node-api";

export interface AdoConfig {
    orgUrl: string;
    pat: string;
}

/**
 * 建立 Azure DevOps WebApi 連線
 */
export function createConnection(config: AdoConfig): azdev.WebApi {
    const authHandler = azdev.getPersonalAccessTokenHandler(config.pat);
    return new azdev.WebApi(config.orgUrl, authHandler);
}

/**
 * 從環境變數取得設定
 */
export function getConfigFromEnv(): AdoConfig {
    const pat = process.env.ADO_PAT;
    const org = process.env.ADO_ORG;

    if (!pat) {
        throw new Error("ADO_PAT environment variable is required");
    }
    if (!org) {
        throw new Error("ADO_ORG environment variable is required");
    }

    return {
        orgUrl: `https://dev.azure.com/${org}`,
        pat,
    };
}
