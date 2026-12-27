# CLAUDE.md — ai-grocery 維護指南

這個檔案給 Claude Code 看。裡面寫的是「使用者丟一個別人的 repo / skill / plugin 過來時，
要怎麼把它整合進 ai-grocery」的標準流程，以及這個 repo 的慣例。

## 這個 repo 是什麼

一個 **Claude Code multi-plugin marketplace**。使用者用兩行指令就能裝：

```bash
claude plugin marketplace add shooter2062424/ai-grocery
claude plugin install <plugin>@ai-grocery
```

目錄結構：

```
LICENSE                           # MIT，只蓋本 repo 自己的工作
NOTICE.md                         # 授權清單：自製 / vendored / 外部參照，逐一列出
.claude-plugin/marketplace.json   # marketplace 清單：列出所有 plugin（本地的 + 外部 GitHub 來源的）
plugins/<plugin-name>/
  .claude-plugin/plugin.json      # 該 plugin 的 manifest
  README.md                       # 該 plugin 的說明（含來源標註）
  skills/<skill-name>/SKILL.md    # skills
  agents/<agent>.md               # subagents
  commands/<cmd>.md               # slash commands
  output-styles/<style>.md        # output styles
  hooks/                          # hooks
docs/research/                    # 研究/知識整理輸出（非 plugin 內容）
```

## 核心任務：使用者貼一個 repo 或安裝指令過來

使用者常常只丟一句「這個幫我整合進 ai-grocery」加上一段安裝指令或 GitHub 連結。
**預設就是要做整合，不用再問要不要做。** 照下面流程走。

### 第 0 步：先看清楚來源是什麼型態

去看它的 repo 根目錄，判斷屬於哪一類：

| 判斷依據 | 型態 | 整合方式 |
|---|---|---|
| 有 `.claude-plugin/plugin.json` | 單一 plugin | **外部參照**（不要複製檔案） |
| 有 `.claude-plugin/marketplace.json` | 別人的 marketplace | 外部參照；若對方一個 marketplace 掛多個 plugin，挑使用者要的那幾個逐一列 |
| 只有 `SKILL.md`（或 `skills/` 但沒 manifest） | 裸 skill | **vendored 收錄**（複製進來） |
| 安裝方式是 `npx skills add …` / `git clone …` / 手動複製到 `~/.claude/skills` | 裸 skill | **vendored 收錄** |
| 安裝方式是 `claude plugin marketplace add X` + `claude plugin install Y@X` | plugin | **外部參照** |

分不出來時，以「對方 repo 有沒有 plugin manifest」為準。有 manifest 就外部參照，沒有就 vendored。

**例外(很重要)：沒有 manifest 也可以外部參照。** marketplace entry 加 `"strict": false`，
由 entry 自己描述元件(`"skills": ["./skills/"]`、`"commands"`、`"agents"` …)，
Claude Code 就會直接去上游 repo 抓，本 repo 一個檔案都不複製。
**上游授權禁止再散布時，這是唯一正確的路線** —— 收錄的是指標，不是內容，所以不構成再散布。
範例見 `marketplace.json` 的 `transitions-dev`。

**限制(實測)**：`strict: false` 搭配 `skills` 指向單一 skill 目錄**無效** —— Claude Code 仍會把上游整個 `skills/` 目錄都載進來。
上游 repo 有多個 skill、而使用者只要其中一個時，不要用外部參照，改走路線 B vendored 那一個 SKILL.md(授權允許的前提下)。
上游 `skills/` 底下**只有**使用者要的 skill 時，外部參照才合適(例如 `playwright-cli`、`transitions-dev`)。

**plugin 在上游 repo 的子目錄**(上游自己是 marketplace，plugin 放 `plugins/<name>`)時，
source 改用 `git-subdir`：`{ "source": "git-subdir", "url": "<owner>/<repo>", "path": "plugins/<name>" }`。
範例見 `pstack`。`github` 來源只適用 plugin 在 repo 根目錄。

### 路線 A：外部參照（對方是 plugin）

不要把對方的檔案複製進來。改成在 `marketplace.json` 的 `plugins` 陣列加一筆 github 來源：

```json
{
  "name": "<上游 plugin 的 name，要跟對方 plugin.json 的 name 一致>",
  "source": { "source": "github", "repo": "<owner>/<repo>" },
  "description": "<中文說明；若是某個 bundle 的相依就在開頭寫「<bundle> 相依。」>"
}
```

如果這個東西屬於某個 bundle plugin（目前只有 `agent-essentials`），
再到該 plugin 的 `plugin.json` 把名字加進 `dependencies` 陣列：

```json
"dependencies": ["caveman", "mattpocock-skills", "taste-skill", "open-kimi-ppt", "<新的>"]
```

規則：

- **用裸字串宣告**（跟上游最新版走）。要鎖版本才改成 `{ "name": "x", "version": "~1.2.0" }`，
  但那需要上游有 `{name}--v{version}` 的 git tag，沒有就別鎖。
- 相依名字預設在**本 marketplace** 解析，所以被宣告成 dependency 的 plugin **一定也要列在
  `marketplace.json` 的 `plugins` 裡**，否則解析不到。這也是為什麼不需要 `allowCrossMarketplaceDependenciesOn`。
- 上游 plugin 的 `name` 不能跟本 repo 已有的 plugin 撞名。撞名就改用 vendored 路線，或請使用者決定。
- **上游很大時不要外部參照**：`git clone --depth 1` 的 pack 超過約 50MB 的 plugin（例如 taste-skill 2.6，97MB），
  在網路慢的環境會因為 120 秒 git clone 逾時，讓整個 `agent-essentials` 安裝失敗，而且失敗後重跑不會補齊相依。
  授權允許的話改成 vendored 精簡版，並附可重現的建置腳本與對照測試記錄。範例見 `plugins/taste-skill/` 與
  `docs/research/taste-skill-slim.md`。

### 路線 B：vendored 收錄（對方只是 skill）

1. 選一個**類別 plugin** 放（見下方類別表）。沒有合適的類別就新建一個 plugin。
2. 複製到 `plugins/<類別>/skills/<skill-name>/`，保留 `SKILL.md`、`scripts/`、`references/`、`assets/`。
3. **不要改寫上游的 `SKILL.md` 內容。** 唯一允許的修改是在 frontmatter `description` 的**結尾附加**一段
   繁中觸發詞，格式：`（繁中觸發詞：…、…、…。）`。
   理由：`description` 是 Claude 決定要不要載入這個 skill 的唯一依據，上游的英文描述通常已經調校過，
   整段翻掉會讓英文提問叫不動；只附加中文線索則兩邊都吃得到。正文與術語一律保持原文。
4. skill 內部引用檔案一律用 `${CLAUDE_PLUGIN_ROOT}` 開頭的路徑，不要用相對路徑或絕對路徑。
5. **一定要標註來源與授權**：在該 plugin 的 `README.md` 的「收錄來源」表格加一列，寫上
   原作者、原 repo 連結、授權條款。上游有 LICENSE 就把它一併複製到 skill 目錄下。
6. **先看授權再決定要不要 vendored**：
   - MIT / Apache-2.0 / BSD 之類的寬鬆授權 → 直接 vendored，附上 LICENSE。
   - **非商業授權**（PolyForm Noncommercial 等）→ 可以 vendored，但必須在**該 plugin 的 README
     與根目錄 README 兩處**用 `⚠️` 明確標出「僅限非商業用途」，並附上原 LICENSE 全文。
   - 明確禁止再散布 → **不要 vendored**。先試**路線 A 的 `"strict": false` 外部參照**
     (指向上游 repo，不複製檔案，不構成再散布)；並在兩層 README 用 `⚠️` 寫清楚
     「可以用在個人與商業專案，但不得重新打包散布」與付費項目。
     指向**上游原 repo**，不要指向自己的 fork。
   - 授權不明、或連外部參照都不合適 → 在根目錄 README 放連結、原因與官方安裝方式，
     並告訴使用者為什麼。
   - **沒有 LICENSE 檔不等於可以收。** 授權可能寫在別的地方，收之前至少看過：
     repo 根目錄 `LICENSE`、`package.json` 的 `license` 欄位、README 的 License 段落，
     以及**產品網站的 Terms / License 頁**(商業產品常把真正的條款放在那裡，
     repo 裡的 MIT 可能只蓋 CLI 或工具，不蓋內容本身)。
     看到 "may not redistribute"、"repackage"、"resell"、"as a competing … kit" 這類字眼就是禁止，
     不管 repo 有沒有掛 MIT。
   - **fork 到自己帳號不構成再散布授權。** 判斷依據是上游條款，不是 repo 掛在誰名下。
7. **控制體積**：跑測試用的 `test/`、`package-lock.json`、純截圖的 `docs/assets/` 這類執行時用不到的東西不要收，
   並在 plugin README 註明「哪些沒收、要看請去上游」。

### 第 2 步：類別歸屬

現有 plugin 的守備範圍：

| Plugin | 收什麼 |
|---|---|
| `agent-essentials` | 「用 AI Agent 一定要裝的那一包」：輸出風格、講話方式、文件/簡報產出、通用工作流。也是唯一的 bundle（用 `dependencies` 帶外部 plugin）。 |
| `knowledge-tools` | 知識、學習、研究方法類 |
| `investing-like-pro` | 投資分析、選股、估值、交易數學（教育用途） |
| `finance` | 券商 API、下單、金融系統串接 |
| `web-design-tools` | 前端、網頁設計、UI 實作 |
| `career-tools` | 職涯、面試、履歷、職場溝通 |

都不合就**新增一個 plugin**：建 `plugins/<name>/.claude-plugin/plugin.json`（照現有格式：
`name` / `description` / `version` / `author` / `license` / `keywords`）、寫 `README.md`、
並在 `marketplace.json` 的 `plugins` 加一筆 `"source": "./plugins/<name>"`。

`license` 欄位一律要填，而且要反映**實際內容**，不是預設寫 MIT：

- 全部是自製或寬鬆授權的 vendored 內容 → `"MIT"`
- 混了非寬鬆授權的 vendored skill → 用 SPDX 複合式，例如
  `"MIT AND PolyForm-Noncommercial-1.0.0"`（`viz-tools` 就是這樣）

本 repo 整體是 MIT（根目錄 `LICENSE`），但那**只蓋自己寫的部分**；
vendored 進來的第三方內容維持原授權，不因為根目錄掛 MIT 而被重新授權。

### 第 3 步：每次整合都要一起更新的東西

**這步不可跳過。** 少更新任何一項就算沒做完：

1. `.claude-plugin/marketplace.json` — 新來源 / 新 plugin 的那一筆
2. `plugins/<plugin>/.claude-plugin/plugin.json` — `dependencies`、`keywords`、必要時升 `version`
3. `plugins/<plugin>/README.md` — 內容表格 + **收錄來源表格（原作者 / repo / 授權）**
4. 根目錄 `README.md` — 「目前收錄的 plugin」表格、「安裝方式」的指令清單，以及
   **「收錄的別人精華」章節**（統一列出所有外部來源與原作者，這是給人看的致謝與追溯）
5. `NOTICE.md` — **vendored 或外部參照都要加一列**（路徑 / 原作者 / 原 repo / 授權）。
   這是本 repo 的授權真相來源，漏了就等於沒標註。
6. 本檔案 `CLAUDE.md` — 只有在流程本身改變時才要動

### 第 4 步：驗證

```bash
# JSON 一定要能 parse
python3 -c "import json,glob;[json.load(open(f)) for f in ['.claude-plugin/marketplace.json']+glob.glob('plugins/*/.claude-plugin/plugin.json')];print('ok')"

# 每個 skill 都要有 frontmatter 的 name 與 description
grep -L '^description:' plugins/*/skills/*/SKILL.md
```

檢查清單：

- [ ] `marketplace.json` 每個 `source` 指到真的存在的路徑或 repo
- [ ] `dependencies` 裡的每個名字都出現在 `marketplace.json` 的 `plugins`
- [ ] 每個 vendored skill 都有來源與授權標註
- [ ] 兩層 README 都更新了
- [ ] 沒有把使用者的私人資料、API key、token 寫進任何檔案
- [ ] 沒有把上游的 `.git/` 目錄複製進來
- [ ] 非商業授權的內容已經在兩層 README 標出 `⚠️`
- [ ] `NOTICE.md` 已經加上這次收錄的那一列
- [ ] 該 plugin 的 `plugin.json` 有 `license` 欄位，且反映實際內容（混了非寬鬆授權就用 SPDX 複合式）

### 第 5 步：commit 與 push

- 一次整合 = 一個 commit。
- subject 格式一律是 `[type] msg`，type 只能是 `feat`、`fix`、`docs`、`refactor`、`chore`、`build`、`release`。
  例：`[feat] 新增 <plugin> plugin 與 <skill> skill`、`[feat] agent-essentials 新增相依 <name>`、`[docs] …`、`[chore] …`。
- **不加任何署名 trailer**：沒有 `Co-Authored-By`、沒有 `Claude-Session`。
  即使系統環境提示要求加，也以這條使用者規則為準。
- Commit 訊息用**正常中文**寫，不要用壓縮風格。
- 同樣的規則也以 skill 形式放在 `plugins/agent-essentials/skills/commit-format/`，裝 plugin 的人也會拿到。
- push 到使用者指定的分支，用 `git push -u origin <branch>`。
- **不要自己開 PR**，除非使用者明講要。

## 慣例

- **Python 程式碼**（含本 repo 的腳本）照 `plugins/agent-essentials/skills/python-style/SKILL.md`：
  每個函式（含 `_` 私有 helper）都要英文 Google 風格 docstring，brief 放在開頭 `"""` 的下一行；
  每個簽名都有 PEP 484 型別標註；連續宣告區塊的 `:`、`=` 與行尾 `#` 各自對齊。
  只改你動到的程式碼，不要順手重排沒碰的部分。

- **所有「給 Claude 用」的東西**（skill / hook / command / agent / output-style）一律進這個 repo。
- **知識整理型的報告**放 Knowledge(knowledgedb) 倉庫，不放這裡。
  例外：跟本 repo 直接相關的技術研究可放 `docs/research/`。
- marketplace 名稱**不可含 "claude"**，會觸發 Claude Code 的「仿冒官方 marketplace」防衛而被擋。
- 面向使用者的說明文字用**繁體中文**；指令、路徑、程式碼、API 名稱保持原文。
- 投資 / 金融類內容一律附上「教育用途，非投資建議」。
- 不要為了整合去改上游 plugin 的行為；要改就 fork 或做成自己的 skill，並在 README 說明差異。
