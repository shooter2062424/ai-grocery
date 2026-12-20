# knowledge-tools

> 知識與學習類工具集：學習方法、思維框架。

## 內含

| 類型 | 名稱 | 用途 |
|---|---|---|
| skill | `rapid-learning` | NotebookLM 三提問快速學習法。 |
| skill | `game-theory-skill` | 博弈論(賽局理論)的結構化思維工具。基於 12 個一手來源的深度調研，提煉 6 個核心原理與完整操作協議：判斷局勢是不是博弈、找出參賽者與各自的策略空間、算不算零和、要不要先出手、對方會怎麼反應。適用於談判、競價/標案策略、產品定價、團隊博弈、任何「我這樣做,對方會怎麼反應」的情境。 |
| skill | `socratic-tutor` | Jane Street 的蘇格拉底式家教:你明說「教我、考我、帶我練到精通」才啟動。先診斷程度,畫 0-5 級技能地圖,用提問逼你推理而不是講課,含間隔複習與最後評測。一般的「解釋 X」不會觸發。 |
| skill | `obsidian-knowledge-base` | **自製**。把一堆資料整理成 Obsidian 風格的互相連結知識庫:一則筆記一個想法、wikilink 與 frontmatter 關係欄位、source 與結論分離、MOC 導覽、**知識衝突不覆蓋而是並存並互連**。**不需要安裝 Obsidian**,產出就是一般資料夾加 `.md`,日後用 Obsidian 打開直接是完整圖譜。附 `scripts/vault_tools.py`:`lint`(壞連結、孤兒、重複檔名、frontmatter 錯誤、衝突互連檢查)、`backlinks`、`rename`(改檔名並重寫所有連結)。 |

## 收錄來源與授權

| Skill | 原作者 | 原 repo | 授權 |
|---|---|---|---|
| `game-theory-skill` | peterfei | [peterfei/forge-skill-game-theory-skill](https://github.com/peterfei/forge-skill-game-theory-skill) | MIT(見上游 `package.json`,上游 repo 本身未附獨立 `LICENSE` 檔) |
| `socratic-tutor` | Jane Street Group | [janestreet/agent_skills](https://github.com/janestreet/agent_skills)(只取 `socratic-tutor/`) | MIT(`LICENSE.md` 隨附於 skill 目錄) |

vendored 的原因：上游只有 `SKILL.md`,沒有 plugin manifest,不是 Claude Code plugin 形式。

完整授權清單見根目錄 [NOTICE.md](../../NOTICE.md)。

vendored 時唯一的修改是在 `SKILL.md` frontmatter 的 `description` 結尾**附加**一行繁中觸發詞；原文(簡中)一字未動。

## 關於 obsidian-knowledge-base

這個 skill 是本 repo 自製,不是 vendored。它提供的是「整理知識庫的流程與知識」,語法只放最小集;
想要完整的 Obsidian 語法(callout、embed、Bases、Canvas、CLI)可另外裝上游官方的 `obsidian` plugin
([obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills),MIT),本 repo 已收錄為獨立選裝:

```bash
claude plugin install obsidian@ai-grocery
```

為什麼不把 `obsidian` 設成 `knowledge-tools` 的相依:`knowledge-tools` 是 `agent-essentials` 的相依,
設了之後所有裝 bundle 的人都會多帶 7 個 Obsidian skill,而多數環境沒有 Obsidian。

`vault_tools.py` 只用 Python 標準函式庫(3.10 以上),只讀寫 `.md` 檔與檔名,不碰 `.obsidian/`、`.git/`。
遵循 Obsidian 的連結規則:wikilink 依檔名解析、不分大小寫。

## 安裝

```bash
claude plugin marketplace add shooter2062424/ai-grocery   # 已加過改用:claude plugin marketplace update ai-grocery
claude plugin install knowledge-tools@ai-grocery
```

裝 `agent-essentials` 的話這個 plugin 會被當相依一起帶進來,不用重複安裝。
