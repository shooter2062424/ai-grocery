# gemini-notebook

> Google 官方 **Gemini Notebook API** 的 MCP 連線。獨立選裝,不在任何 bundle 內。

遠端 MCP server:`https://notebook.googleapis.com/mcp`(Streamable HTTP)。
這個 plugin 只帶連線設定與一支取 token 的小腳本,**不複製 Google 的任何內容**。

## 提供的 tools(共 7 個,依官方文件)

| tool | 用途 |
|---|---|
| `create_notebook` | 建立 notebook |
| `get_notebook` / `list_notebooks` / `update_notebook` | 查詢、列出(可篩選自己擁有或分享給我的)、改名 |
| `create_source` | 加入來源:網頁 URL、YouTube 影片、純文字、Markdown |
| `get_source` | 查來源狀態:`PROCESSING`、`ACTIVE`、`FAILED` |
| `list_sources` | 列出 notebook 的來源 |

上傳檔案**不是** MCP tool,要另外呼叫 REST 的 `UploadSource`。

## ⚠️ 限制(官方文件)

- **Public Preview**。
- **只支援個人 Google 帳號**。Workspace 帳號會得到 `403 PERMISSION_DENIED`(`WORKSPACE_ACCOUNT_NOT_SUPPORTED`)。
- 該帳號要先登入過 <https://notebook.google.com> 一次,否則 `create_notebook` 回 `404 NOT_FOUND`("Account not found for user.")。
- 不吃 API key,只吃 OAuth 2.0 Bearer token。
- 需要一個 Google Cloud 專案,並在其中啟用 `notebook.googleapis.com`。
- 官方文件沒有寫配額、地區與價格,也沒有寫條款。

## 安裝

```bash
claude plugin marketplace add shooter2062424/ai-grocery   # 已加過改用:claude plugin marketplace update ai-grocery
claude plugin install gemini-notebook@ai-grocery
```

## 一次性設定

```bash
export GOOGLE_CLOUD_PROJECT="你的專案 ID"          # 或 gcloud config set project <id>
gcloud services enable notebook.googleapis.com --project="$GOOGLE_CLOUD_PROJECT"
gcloud auth application-default login \
  --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/notebook"
```

想只讀不寫,把 scope 的 `notebook` 換成 `notebook.readonly`。

## token 怎麼處理

官方的做法是把一小時就過期的 token 寫死在 `claude mcp add --header` 裡,過期要重設。
這個 plugin 改用 MCP 設定的 `headersHelper`:每次連線時執行 `scripts/get-headers.sh`,
用 `gcloud auth application-default print-access-token` 現換 token,並帶上
`x-goog-user-project`。token 不寫進任何檔案。專案 ID 取自 `GOOGLE_CLOUD_PROJECT`,沒有的話取 `gcloud config` 的專案。

- `headersHelper` 有 10 秒上限,腳本只呼叫 `gcloud`,通常 1 到 2 秒。
- 找不到 `gcloud`、沒有專案、沒有 ADC 憑證時,腳本會在 stderr 說明該做什麼並結束,MCP 連線會失敗。
- 隱私:你的 notebook 內容與你加入的來源會送到 Google 的伺服器,這是這個服務本身的行為。

## 驗證狀態

- `claude plugin validate` 通過,隔離設定下安裝成功。
- `headersHelper` 腳本用假的 `gcloud` 測過成功與三種失敗路徑。
- `claude mcp list` 實測:腳本拿不到憑證時,連線失敗(`Incompatible auth server: does not support dynamic client registration`,Claude Code 退回 OAuth 探索);腳本有輸出 header 時,顯示 `Connected`。後者用的是**假 token**,表示 Google 端點接受連線握手,不代表 token 有效。
- **沒有用真實 Google 帳號呼叫過任何 tool**:測試環境沒有 Google 帳號與 Cloud 專案,所以 7 個 tools 實際能不能用、授權錯誤長什麼樣,都沒驗證。

## 來源

- 官方文件:<https://developers.google.com/notebook/docs/mcp>、<https://developers.google.com/notebook/docs/authentication>
- 本 plugin(連線設定與腳本)為本 repo 自製,MIT。服務本身屬於 Google,受其條款約束。
