# knowledge-tools

> 知識與學習類工具集：學習方法、思維框架。

## 內含

| 類型 | 名稱 | 用途 |
|---|---|---|
| skill | `rapid-learning` | NotebookLM 三提問快速學習法。 |
| skill | `game-theory-skill` | 博弈論(賽局理論)的結構化思維工具。基於 12 個一手來源的深度調研，提煉 6 個核心原理與完整操作協議：判斷局勢是不是博弈、找出參賽者與各自的策略空間、算不算零和、要不要先出手、對方會怎麼反應。適用於談判、競價/標案策略、產品定價、團隊博弈、任何「我這樣做,對方會怎麼反應」的情境。 |
| skill | `socratic-tutor` | Jane Street 的蘇格拉底式家教:你明說「教我、考我、帶我練到精通」才啟動。先診斷程度,畫 0-5 級技能地圖,用提問逼你推理而不是講課,含間隔複習與最後評測。一般的「解釋 X」不會觸發。 |

## 收錄來源與授權

| Skill | 原作者 | 原 repo | 授權 |
|---|---|---|---|
| `game-theory-skill` | peterfei | [peterfei/forge-skill-game-theory-skill](https://github.com/peterfei/forge-skill-game-theory-skill) | MIT(見上游 `package.json`,上游 repo 本身未附獨立 `LICENSE` 檔) |
| `socratic-tutor` | Jane Street Group | [janestreet/agent_skills](https://github.com/janestreet/agent_skills)(只取 `socratic-tutor/`) | MIT(`LICENSE.md` 隨附於 skill 目錄) |

vendored 的原因：上游只有 `SKILL.md`,沒有 plugin manifest,不是 Claude Code plugin 形式。

完整授權清單見根目錄 [NOTICE.md](../../NOTICE.md)。

vendored 時唯一的修改是在 `SKILL.md` frontmatter 的 `description` 結尾**附加**一行繁中觸發詞；原文(簡中)一字未動。

## 安裝

```bash
claude plugin marketplace add shooter2062424/ai-grocery   # 已加過改用:claude plugin marketplace update ai-grocery
claude plugin install knowledge-tools@ai-grocery
```

裝 `agent-essentials` 的話這個 plugin 會被當相依一起帶進來,不用重複安裝。
