# obsidian-knowledge-base 設計與實測記錄

日期:2026-12-20。起因:使用者要把 [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) 的精神帶進來,讓 AI 整理知識庫時能產出符合 Obsidian 連結結構的內容,**且環境不一定有 Obsidian**。

## 決定

- `obsidian` plugin(上游官方,7 個 skill)先前已以外部參照收錄為獨立選裝。上游 skill 教的是**語法與工具**(Obsidian CLI、Bases、Canvas),不教「怎麼把一堆資料整理成連結良好的知識庫」,而且多數要有 Obsidian 才有意義。
- 所以另外自製 `knowledge-tools/skills/obsidian-knowledge-base`:只用純 markdown 與 wikilink,提供**流程**(盤點、source 筆記、原子筆記、連結 pass、MOC、驗收、維護)與**知識衝突處理**。語法只放最小集,進階語法指向上游 skill。
- 不把 `obsidian` 設為 `knowledge-tools` 的相依:`knowledge-tools` 在 `agent-essentials` 之下,會讓所有 bundle 使用者多帶 7 個 skill。
- 附 `scripts/vault_tools.py`(標準函式庫):`lint`、`backlinks`、`rename`。讓「整理好了」可以用數字驗收;沒有 Obsidian 時,改名後連結也不會自動更新,所以需要 `rename`。

## 單元測試(手工測試庫)

7 則筆記的測試庫,刻意放入各種問題。結果:

| 情境 | 結果 |
|---|---|
| 重複檔名 `notes/DNS.md`、`notes/dup/DNS.md` | `duplicate_names` 抓到 |
| frontmatter 未加引號的 `related: [[X]]` | `unquoted_wikilink_in_frontmatter` 抓到 |
| 缺 `type` | `missing_frontmatter` 抓到 |
| 不存在的 `[[Missing Note]]` | `unresolved_links` 抓到 |
| 程式碼區塊與行內程式碼裡的 `[[...]]` | 正確略過 |
| `![[diagram.png]]` 附件嵌入 | 不算壞連結 |
| `[[tls]]` 指向 `tls.md`、`[[notes/DNS\|別名]]` | 大小寫與路徑形式都能解析 |
| `contradicts` 只有單向、`status: superseded` 沒人 `supersedes` | 各自警告 |
| `rename "TCP handshake" "TCP three-way handshake" --apply` | 檔名與 4 處連結(含 frontmatter)都改了,顯示文字保留為 `[[新名\|舊名]]` |

限制:YAML 用最小解析器,巢狀 map 會被略過;`rename` 只改 wikilink,不改 `[文字](檔名.md)`。

## 端到端測試

用 headless `claude -p`(隔離設定、只載入 `knowledge-tools`)餵三份刻意設計的原始文件,要求用這個 skill 整理成知識庫。

- `postmortem-2025.md`:事故歷時 **45 分鐘**,Alice 決定改 allkeys-lru,值班者 Bob。
- `incident-review-2026.md`:同一事故,更正為 **52 分鐘**(前次在警報解除時停表);Bob 已轉組、Alice 現為可靠性負責人;提出規則「每個 cache 都要有明確淘汰策略」。
- `cache-notes.md`:LRU、noeviction、allkeys-lru 的概念說明。

結果(10 個回合、約 US$0.56,原始檔未被修改):

- 產出 20 則筆記:3 則 source、14 則原子筆記(概念、事件、人物、決策、主張、一則未解問題)、3 則 MOC(Home、Incidents、Caching)。
- 跑 `lint` 後 errors 與 warnings 全部為 0。依模型自述,第一次 lint 有一個 error(問句檔名結尾是 `?`),它用 `rename` 改名並由腳本重寫了 4 處連結;這段過程我沒有重播,只驗證了最終結果。
- **時間不同的衝突**:「45 分鐘」與「52 分鐘」各是一則 claim。45 分鐘那則標 `status: superseded`、`confidence: low`,頂端寫明「被 52 分鐘取代,原因:停表時間點不同」;52 分鐘那則 `supersedes` 它。舊值沒有被刪。
- **深一層的衝突**:模型自己發現「規則要求每個 cache 都要有明確淘汰策略」與「事故當時其實設了 noeviction」之間有矛盾(設了不等於設對),**建了一則 question 筆記而不是自行選邊**,並在規則那則決策筆記標為 proposed。
- 人物筆記保留了角色隨時間的變化(Bob 轉組、Alice 升任)。

## 限制

- 端到端只跑一次、三份很小的文件,沒有測大量資料(數百份以上)的表現與耗時,也沒有跟沒有這個 skill 的基線比較。
- 沒有在真正的 Obsidian 裡打開產出的庫,所以「Obsidian 開啟後圖譜正常」是依其連結規則推論,不是看過。
- 模型自己的 lint 報告我有重跑確認(0 errors、0 warnings),但「分類是否合理、拆得夠不夠原子」是主觀判斷,沒有量化。
