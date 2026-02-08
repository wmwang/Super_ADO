# Azure DevOps MCP 官方工具清單與目前實作比較

這份文件列出了官方 Azure DevOps MCP Server 提供的所有工具，並標記了目前專案 (`AI DevOps Assistant`) 已實作的部分。您可以根據此清單決定未來要擴充哪些功能。

> **狀態圖例**：
> - ✅ **已實作 (Implemented)**：目前專案已支援
> - ❌ **未實作 (Missing)**：目前專案尚未支援
> - ⚠️ **部分支援 (Partial)**：功能支援但不完整

## 1. Core (核心功能)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_core_list_projects` | 列出組織中的所有專案 | ✅ `list_projects` |
| `ado_core_list_project_teams` | 列出專案中的團隊 | ✅ `list_teams` |
| `ado_core_get_identity_ids` | 搜尋使用者 ID | ❌ |

## 2. Repos (Git 儲存庫與 PR)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_repo_list_repos_by_project` | 列出專案中的儲存庫 | ✅ `list_repos` |
| `ado_repo_get_repo_by_name_or_id` | 取得單一儲存庫詳情 | ❌ |
| `ado_repo_list_branches_by_repo` | 列出儲存庫分支 | ✅ `list_branches` |
| `ado_repo_get_branch_by_name` | 取得單一分支詳情 | ❌ |
| `ado_repo_list_my_branches_by_repo` | 列出「我」的分支 | ❌ |
| `ado_repo_create_branch` | 建立新分支 | ❌ |
| `ado_repo_list_pull_requests_by_repo_or_project` | 列出 PR | ✅ `list_pull_requests` |
| `ado_repo_get_pull_request_by_id` | 取得 PR 詳情 | ✅ `get_pull_request` |
| `ado_repo_create_pull_request` | 建立新 PR | ❌ |
| `ado_repo_update_pull_request` | 更新 PR (標題、描述、狀態) | ❌ |
| `ado_repo_list_pull_requests_by_commits` | 依 Commit ID 搜尋 PR | ❌ |
| `ado_repo_create_pull_request_thread` | 在 PR 建立評論串 | ❌ |
| `ado_repo_list_pull_request_threads` | 列出 PR 評論串 | ❌ |
| `ado_repo_update_pull_request_thread` | 更新評論串狀態 | ❌ |
| `ado_repo_reply_to_comment` | 回覆 PR 評論 | ❌ |
| `ado_repo_list_pull_request_thread_comments` | 列出評論串的回覆 | ❌ |
| `ado_repo_update_pull_request_reviewers` | 新增/移除 PR 審核者 | ❌ |
| `ado_repo_search_commits` | 搜尋 Commits | ❌ |

## 3. Pipelines (CI/CD 管線)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_pipelines_get_builds` | 列出建置 (Builds) | ✅ `list_builds` |
| `ado_pipelines_get_build_log` | 取得建置日誌 | ❌ |
| `ado_pipelines_get_build_log_by_id` | 取得特定 ID 的建置日誌 | ❌ |
| `ado_pipelines_get_build_status` | 取得建置狀態 | ❌ |
| `ado_pipelines_get_build_changes` | 取得建置變更內容 | ❌ |
| `ado_pipelines_get_build_definitions` | 列出建置定義 (Pipelines) | ✅ `list_pipelines` |
| `ado_pipelines_get_build_definition_revisions` | 取得定義修訂歷史 | ❌ |
| `ado_pipelines_create_pipeline` | 建立新 Pipeline | ❌ |
| `ado_pipelines_run_pipeline` | 觸發 Pipeline 執行 | ❌ |
| `ado_pipelines_list_runs` | 列出 Pipeline 執行記錄 | ✅ `get_pipeline_runs` |
| `ado_pipelines_get_run` | 取得單一執行詳情 | ❌ |
| `ado_pipelines_update_build_stage` | 更新建置階段 (Retry/Cancel) | ❌ |

## 4. Work Items (工作項目)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_wit_get_work_item` | 取得工作項目詳情 | ✅ `get_work_item` |
| `ado_wit_create_work_item` | 建立新工作項目 | ✅ `create_work_item` |
| `ado_wit_update_work_item` | 更新工作項目 | ✅ `update_work_item` |
| `ado_wit_get_work_items_batch_by_ids` | 批次取得工作項目 | ❌ |
| `ado_wit_list_work_item_comments` | 列出工作項目評論 | ❌ |
| `ado_wit_add_work_item_comment` | 新增評論 | ❌ |
| `ado_wit_list_work_item_revisions` | 列出修訂歷史 | ❌ |
| `ado_wit_get_work_item_type` | 取得工作項目類型定義 | ❌ |
| `ado_wit_my_work_items` | 列出指派給我的工作項目 | ❌ |
| `ado_wit_get_query` | 取得 Query 定義 | ❌ |
| `ado_wit_get_query_results_by_id` | 執行已儲存的 Query | ❌ |
| `ado_wit_add_child_work_items` | 新增子項目 | ❌ |
| `ado_wit_update_work_items_batch` | 批次更新 | ❌ |
| `ado_wit_work_items_link` | 連結工作項目 | ❌ |
| `ado_wit_work_item_unlink` | 解除連結 | ❌ |
| `ado_wit_add_artifact_link` | 連結 Git/Build 等資源 | ❌ |
| `ado_wit_link_work_item_to_pull_request` | 連結至 PR | ❌ |
| `ado_wit_list_backlogs` | 列出 Backlogs | ❌ |
| `ado_wit_list_backlog_work_items` | 列出 Backlog 內容 | ❌ |
| `ado_wit_get_work_items_for_iteration` | 列出 Iteration 中的項目 | ❌ |

## 5. Work / Sprints (迭代與容量)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_work_list_iterations` | 列出專案 Iterations | ⚠️ (僅列出 Team Iterations) |
| `ado_work_list_team_iterations` | 列出團隊 Iterations | ✅ `list_iterations` |
| `ado_work_get_team_capacity` | 取得團隊容量 | ❌ |
| `ado_work_update_team_capacity` | 更新團隊容量 | ❌ |
| `ado_work_get_iteration_capacities` | 取得 Iteration 容量 | ❌ |
| `ado_work_create_iterations` | 建立新的 Iterations | ❌ |
| `ado_work_assign_iterations` | 指派 Iterations 給團隊 | ❌ |

## 6. Search (搜尋)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_search_code` | 搜尋程式碼 | ✅ `search_code` |
| `ado_search_workitem` | 搜尋工作項目 | ✅ `search_work_items` |
| `ado_search_wiki` | 搜尋 Wiki | ❌ |

## 7. Wiki (知識庫)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_wiki_list_wikis` | 列出 Wikis | ❌ |
| `ado_wiki_get_wiki` | 取得 Wiki詳情 | ❌ |
| `ado_wiki_list_pages` | 列出頁面 | ❌ |
| `ado_wiki_get_page` | 取得頁面中繼資料 | ❌ |
| `ado_wiki_get_page_content` | 取得頁面內容 | ❌ |
| `ado_wiki_create_or_update_page` | 建立或更新頁面 | ❌ |

## 8. Advanced Security (進階安全)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_advsec_get_alerts` | 取得安全警示 | ❌ |
| `ado_advsec_get_alert_details` | 取得警示詳情 | ❌ |

## 9. Test Plan (測試計畫)
| 工具名稱 | 描述 | 狀態 |
|---|---|---|
| `ado_testplan_list_test_plans` | 列出測試計畫 | ❌ |
| `ado_testplan_create_test_plan` | 建立測試計畫 | ❌ |
| `ado_testplan_list_test_suites` | 列出測試套件 | ❌ |
| `ado_testplan_create_test_suite` | 建立測試套件 | ❌ |
| `ado_testplan_list_test_cases` | 列出測試案例 | ❌ |
| `ado_testplan_create_test_case` | 建立測試案例 | ❌ |
| `ado_testplan_update_test_case_steps` | 更新測試案例步驟 | ❌ |
| `ado_testplan_add_test_cases_to_suite` | 將案例加入套件 | ❌ |
| `ado_testplan_show_test_results_from_build_id`| 顯示建置的測試結果 | ❌ |
