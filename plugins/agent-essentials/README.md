# agent-essentials

> 用 AI Agent 就一定要裝的那一包。

Claude Code 預設會做事,但輸出往往是一整面的 markdown 流水帳。這個 plugin 把「怎麼講」跟「產出什麼」補起來:
一組可切換的**輸出風格**,加上一組把結果變成**可讀文件/簡報**的能力。

## 內含(本體)

| 類型 | 名稱 | 用途 |
|---|---|---|
| output-style | `eli5` | 全程用「解釋給指定對象聽」的方式回答:先白話結論與類比,再依對象深度補細節。`/output-style eli5` 啟用。 |
| skill | `eli5` | 同樣的解釋框架,但只在單次請求觸發(說「ELI5」「解釋給我媽聽」「dumb it down」時)。 |
| skill | `humanizer-zh-tw` | 去除文字裡的 AI 生成痕跡(誇大象徵、宣傳語言、破折號過度、三段式法則、否定式排比…),繁中版。 |
| skill | `python-style` | 寫、改、審 Python 時套用:每個函式(含 `_` 私有 helper)都要英文 Google 風格 docstring,brief 放在開頭 `"""` 的**下一行**;每個簽名都有 PEP 484 型別標註(內建泛型、`X \| None`、`from __future__ import annotations`);連續宣告區塊(常數、Enum、dataclass 欄位)的 `:`、`=` 與行尾 `#` 註解各自對齊成一欄。 |
| skill | `commit-format` | 每次 commit 前套用:subject 必須是 `[type] msg`,type 只能是 `feat` / `fix` / `docs` / `refactor` / `chore` / `build` / `release`;**不加**任何署名 trailer(沒有 `Co-Authored-By`、沒有 `Claude-Session`)。 |
| skill | `html-artifacts` | 該用版面/顏色/圖表/互動說清楚的內容,產出自帶樣式的單檔 HTML,而不是 markdown。 |

output-style 與 skill 版的 `eli5` 差別:**風格是整個 session 都套用,skill 是單次觸發**。想全程講白話就切風格;偶爾一句「這段 ELI5 一下」就靠 skill。

## 相依 plugin(自動一起安裝)

以下九個已寫在本 plugin `plugin.json` 的 `dependencies` 裡,
安裝 agent-essentials 時 Claude Code 會自動把它們一起裝好、一起啟用。
前六個是獨立維護的外部 plugin(含 pstack、asd-ste100),後三個是本 marketplace 的姊妹 plugin:

| Plugin | 來源 | 用途 |
|---|---|---|
| `caveman` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | 穴居人講話模式,實測砍約 65% 輸出 token,技術準確度不變。 |
| `mattpocock-skills` | [mattpocock/skills](https://github.com/mattpocock/skills) | 工程工作流與生產力(上游 v1.3.1,27 個 skill):grilling、to-spec / to-tickets / implement-spec、TDD、code review、triage、domain modeling、pr、retro、handoff、writing-for-agents 等。 |
| `taste-skill` | 本 marketplace 的 vendored 精簡版,原作 [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)(MIT) | Taste Skill 2.6:設計並檢查有質感的網站、landing page、作品集、儀表板,與介面文案。 |
| `open-kimi-ppt` | [shooter2062424/open-kimi-ppt-skill](https://github.com/shooter2062424/open-kimi-ppt-skill) | 以 PPTD 格式做簡報:建立/編輯/仿製/匯出,產出可編輯專案 + 內嵌字型的 .pptx。 |
| `asd-ste100` | [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill)(MIT) | 把有歧義的英文改寫成 ASD-STE100 簡化技術英文,給 agent 或下游系統讀的 tool description、錯誤訊息、指令、system prompt、狀態回報。附 `ste-lint.py` 結構規則 linter。 |
| `pstack` | [michael-denyer/pstack-claude](https://github.com/michael-denyer/pstack-claude)(原作 [Lauren Tan / poteto](https://github.com/cursor/plugins/tree/main/pstack),MIT) | 「想跑得快,先挖得深」。63 個 skill(`poteto-mode`、`principle-*` 工程原則、`tdd`、`deslop`、`unslop`、`babysit`、`fix-ci`、`interrogate`、`architect`、`arena`…)加 agents 與 hooks。插件在上游 repo 的 `plugins/pstack` 子目錄,用 `git-subdir` 來源參照。 |
| `viz-tools` | 本 marketplace([README](../viz-tools/README.md)) | 圖解與圖表:`archify`(架構/時序/資料流/狀態機圖 → 可探索單檔 HTML)、`lieflat-charts`(圖表與整頁報告),並再帶入外部的 `diagram-design`。 |
| `content-tools` | 本 marketplace([README](../content-tools/README.md)) | 內容寫作產線:`viral-hooks`(開頭)→`storytelling`(內文)→`dumbify`(好懂)→`anti-ai-writing`(去 AI 味)。 |
| `knowledge-tools` | 本 marketplace([README](../knowledge-tools/README.md)) | 學習方法與思維框架:`rapid-learning`(NotebookLM 三提問快速學習法)、`game-theory-skill`(博弈論結構化思維工具)。 |

九個都以裸字串宣告(跟著上游最新版走),且都在同一個 marketplace,所以不需要 git tag 或跨 marketplace 允許清單。

`viz-tools` 自己也宣告了一個相依 `diagram-design`([cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design)),所以會一起被拉進來。

## 安裝

在終端機:

```bash
claude plugin marketplace add shooter2062424/ai-grocery   # 已加過改用:claude plugin marketplace update ai-grocery
claude plugin install agent-essentials@ai-grocery         # 相依會一起裝進來
claude plugin list                                        # 確認全部都在
```

`caveman` 靠 SessionStart hook 生效,安裝後要重開一個 session。

⚠️ 相依鏈裡的 `lieflat-charts`(在 `viz-tools` 內)是 **PolyForm Noncommercial** 授權,只能非商業使用,細節見 [viz-tools README](../viz-tools/README.md)。

相依若沒被拉進來(marketplace 沒加、被停用、解析失敗),在 session 內跑 `/agent-essentials:setup` 排查修復。

## 更新

```bash
claude plugin marketplace update            # 先更新 marketplace 清單(不指名 = 全部)
claude plugin update agent-essentials       # 再更新本 plugin

# 連相依一起更新(claude plugin update 一次只吃一個名字,所以用迴圈)
# PowerShell:
claude plugin list --json | ConvertFrom-Json | ForEach-Object { $_.id.Split('@')[0] } | Select-Object -Unique | ForEach-Object { claude plugin update $_ }
# bash:
claude plugin list --json | jq -r '.[].id | split("@")[0]' | sort -u | xargs -n1 claude plugin update
```

更新完要重開 session 才會套用。非 Anthropic 的 marketplace 預設不自動更新,
想讓它自己跟上就在 `/plugin` 介面把 ai-grocery 的 auto-update 打開(auto-update 會更新所有已安裝 plugin,含自動安裝的相依)。

⚠️ 只跑 `claude plugin update agent-essentials` **不保證**把 caveman 等既有相依也升級 ——
官方文件只保證更新 bundle 本身、以及補裝新版 bundle 新增的相依。要確保相依也更新就用上面的迴圈,或開 auto-update。

注意:vendored 的 `eli5` / `humanizer-zh-tw` / `html-artifacts` 是隨本 plugin 一起更新的,
上游 repo 有新版時要手動重抓再 commit,`claude plugin update` 不會幫你同步上游。

## 用法速查

```
/output-style eli5          # 整個 session 講白話
/output-style default       # 切回預設
「把這段 humanize 一下」      # 觸發 humanizer-zh-tw
「幫我寫一份 X 的 writeup」   # 觸發 html-artifacts,產出單檔 HTML
「做一份 X 的簡報」           # 觸發 open-kimi-ppt,產出 .pptd + .pptx
```

## 來源與授權

`skills/eli5` 取自 [dreambigou/eli5](https://github.com/dreambigou/eli5);`output-styles/eli5.md` 由該 skill 改寫成 output-style 並中文化。
`skills/humanizer-zh-tw` 取自 [kevintsai1202/Humanizer-zh-TW](https://github.com/kevintsai1202/Humanizer-zh-TW)(其上游為 op7418/humanizer-zh、blader/humanizer)。
`skills/html-artifacts` 取自 [dogum/html-artifacts](https://github.com/dogum/html-artifacts)。
以上三者原專案皆為 MIT,內嵌於此僅為讓一次安裝就能用;上游更新需手動同步。

## 規則 skill 的限制

`python-style` 與 `commit-format` 是 skill:Claude 判斷到寫 Python 或要 commit 時才會載入,不是每個 session 都常駐。
Plugin 沒辦法替使用者放常駐的 `CLAUDE.md`。要強制每次都遵守,請把同樣幾行也寫進你專案自己的 `CLAUDE.md`。
