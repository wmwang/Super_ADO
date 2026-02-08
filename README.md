# AI DevOps 助手

基於 Azure DevOps MCP 與 OpenAI 的自然語言 DevOps 操作助手。

## 專案結構

```
nodal-voyager/
├── ado-mcp-server/    # Azure DevOps MCP Server (PAT 認證)
├── chat-app/          # Chat 應用程式
│   ├── backend/       # Python FastAPI
│   └── frontend/      # Web UI
└── .env.example       # 環境變數範本
```

## 快速開始

### 1. 環境設定

```bash
cp .env.example .env
# 編輯 .env 填入必要設定
```

### 2. 啟動 MCP Server

```bash
cd ado-mcp-server
npm install
npm run build
npm start
```

### 3. 啟動 Chat App

```bash
cd chat-app/backend

# 建立虛擬環境（首次）
python3 -m venv venv

# 啟動虛擬環境
source venv/bin/activate

# 安裝依賴
pip install -r requirements.txt

# 啟動後端
python main.py
```

### 4. 開啟前端

```bash
cd chat-app/frontend
# 使用任意 HTTP Server 開啟，或直接開啟 index.html
python -m http.server 3000
```

## 環境變數

| 變數名稱 | 說明 |
|---------|------|
| `ADO_PAT` | Azure DevOps Personal Access Token |
| `ADO_ORG` | Azure DevOps 組織名稱 |
| `OPENAI_API_KEY` | OpenAI API Key |
| `OPENAI_BASE_URL` | (選填) OpenAI API Base URL |
| `OPENAI_MODEL` | (選填) 模型名稱，預設 `gpt-4o` |

## License

MIT
