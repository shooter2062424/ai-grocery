# SelfGraph 評估與實驗記錄

日期:2026-11-15。對象:[hydra-db/selfgraph](https://github.com/hydra-db/selfgraph) 0.2.1(Apache-2.0)。使用者關心的賣點:解決知識衝突、整理大量資料。

## 結論

**不建議加入 ai-grocery。**

- 它是 Python/TypeScript SDK(外加 CLI 與 MCP server),不是 Claude Code plugin。上游沒有 plugin manifest,根目錄只有一份教人用 SDK 的 `SKILL.md`。
- 「解衝突」在不用 LLM 時只靠 schema 的 `max_count` 規則,能用但需要你先定義規則;無 schema 又無 LLM 時,衝突完全不處理。
- 不用 LLM 的文字抽取幾乎不能用(見實驗三)。
- 規模:在內嵌的 Kuzu 上,2.5 萬人、2.5 萬條關係就要 3 分多鐘載入、2.2GB RAM,時間點查詢(`as_of`)53 秒,且超線性成長。
- 沒測到:`contradiction="llm"`、`level="max"` 的 LLM 抽取與 LLM 解衝突(沒有 API key),這是它主打的功能,**未驗證**。

## 環境

4 核、15GB RAM 容器。`pip install "selfgraph[kuzu,tokenizer,mcp]"`,Python 3.x venv,後端用內嵌的 Kuzu 0.11.3(無伺服器)。沒有裝 spaCy(`ner` extra),沒有設定 LLM。實驗腳本:[`selfgraph-bench/exp.py`](selfgraph-bench/exp.py)。每項只跑一次。

## 實驗一:schema 規則解衝突與時間旅行

Schema:`WORKS_AT` 的 `from.max_count = 1`。依序寫入 Ann 在 Acme(2020)、Globex(2022)、Initech(2024)。

| `contradiction` | 警告 | 現在查「Ann 在哪工作」 | `as_of=2021-06-01` |
|---|---|---|---|
| `warn`(預設) | 2 個 `contradiction` | Initech、Globex、Acme 三條都有效 | Acme |
| `supersede` | 2 個 `relation_superseded` | 只剩 Initech | Acme |
| `off` | 無 | 三條都有效 | Acme |

`supersede` 把舊關係退役並保留歷史,`as_of` 能讀回 2021 年的答案。這項功能如宣稱般可用。限制:必須先替每種關係寫 `max_count`,規則是人定的,不是自動發現的衝突。

## 實驗二:沒有 schema、沒有 LLM

同樣的 Acme 到 Globex 兩筆。預設層級(`balanced`,`contradiction=warn`):**沒有任何警告,兩條都有效**。LLM-free 狀態下,規則未涵蓋的衝突不會被偵測。

## 實驗三:不用 LLM 的文字抽取

三句英文,包含「Ann Lee works at Acme」「Ann Lee left Acme and joined Globex as CTO」。退回 regex 層(spaCy 未裝):

- 所有實體型別都是 `Thing`。
- 所有關係都是 `RELATED_TO`,沒有 `WORKS_AT`。
- 把句首的「In」抽成實體,「CTO」也被當成公司層級的實體。

所以從散文偵測衝突必須有 LLM;LLM-free 路線不能用在這件事上。

## 實驗四:實體解析

先寫 `International Business Machines`(別名 `IBM`)與 `Acme Corp`,再寫 `IBM`、`Acme Inc`、`Acme Corporaton`(拼錯)、`Big Blue`。

| 模式 | 最終實體 |
|---|---|
| `exact` | 5 個(`IBM` 沒合併) |
| `default` | 4 個(`IBM` 靠別名合併;拼錯的 `Acme Corporaton` 沒合併) |
| `fuzzy` | 3 個(拼錯的也合併;`Big Blue` 沒合併,需要 LLM) |

`Acme Inc` 與 `Acme Corp` 在所有模式都因為 id 推導而同為 `company:acme`。

## 實驗五:規模(Kuzu,`supersede`)

N 個人、N/20 家公司,每人一條 `WORKS_AT`;之後 10% 的人換公司(觸發 `supersede`)。

| N | 載入 | 換公司更新 | 磁碟 | 尖峰 RSS | `retrieve` 現況 | `retrieve as_of` |
|---|---|---|---|---|---|---|
| 1 萬 | 60 秒 | 1000 筆 11.7 秒 | 70MB | 969MB | 1.4 秒 | 12.7 秒 |
| 2.5 萬 | 194 秒 | 2500 筆 22.3 秒 | 372MB | 2.2GB | 2.1 秒 | 53 秒 |
| 5 萬 | 超過 280 秒,我中止 | - | - | - | - | - |

- 成長超線性:資料量 2.5 倍,磁碟 5 倍、`as_of` 查詢 4 倍。
- 查詢結果雜訊大:問「Person 5 在哪工作」,回來的上下文混了同公司的其他人(公司節點是 hub)。正確答案(Company 12)有出現。
- 這是內嵌 Kuzu 的結果。換 Neo4j、Memgraph 等可能不同,沒有測。

## 限制與未驗證

- 沒有測任何 LLM 功能:LLM 抽取、`contradiction="llm"`、`resolver="llm"`、embeddings。
- 沒有測 CLI、MCP server、Neo4j/FalkorDB 後端、`check_answerable`、`maintenance`(decay/prune)。
- 每項只跑一次,資料是合成的規則資料,不代表真實文件。
