# 筆記類型與 frontmatter

所有筆記共用欄位:

| 欄位 | 說明 |
|---|---|
| `type` | `source` / `concept` / `entity` / `claim` / `decision` / `question` / `moc` / `log` |
| `created` | 建立日期 `YYYY-MM-DD` |
| `updated` | 最後實質修改日期 |
| `tags` | 只放狀態與粗分類 |
| `aliases` | 別名、縮寫、舊名(連結不吃別名,只供搜尋與合併用) |
| `status` | `stub` / `draft` / `stable` / `stale` / `superseded` |

關係欄位(**值一律加引號**,多個用 YAML list):`up`、`related`、`sources`、`supersedes`、`contradicts`。

## source

```markdown
---
type: source
created: 2026-01-15
medium: article        # article | paper | video | transcript | doc | web
origin: https://example.com/post   # 或檔名
author: 某某
published: 2025-12-30
status: stable
---
# 來源標題

**一句話摘要。**

## 重點
- ...

## 由此抽出的筆記
- [[概念 A]]
- [[主張 B]]
```

## concept / entity

```markdown
---
type: concept
created: 2026-01-15
updated: 2026-01-15
aliases: [縮寫, 英文名]
up: "[[網路 MOC]]"
related: ["[[相關概念]]"]
sources: ["[[來源標題]]"]
status: draft
---
# 概念名稱

一到兩句定義。

## 說明
內文,第一次提到其他概念就連:[[相關概念]] 會影響…

## 出處
- [[來源標題]]:這份來源怎麼說
```

## claim(有真假可爭論的主張)

```markdown
---
type: claim
confidence: medium      # low | medium | high
as_of: 2026-01-15       # 這個說法在什麼時間點成立
sources: ["[[來源 A]]", "[[來源 B]]"]
contradicts: ["[[另一個主張]]"]
status: draft
---
# 主張標題(一句完整的話)

證據與推理。

## 反例與限制
- ...
```

## decision

```markdown
---
type: decision
date: 2026-01-15
status: stable          # 被推翻時改 superseded
supersedes: ["[[舊決策]]"]
sources: ["[[討論紀錄]]"]
---
# 決策標題

**決定**:...
**原因**:...
**放棄的選項**:...
**何時重新檢視**:...
```

## question(未解問題)

```markdown
---
type: question
status: open            # open | answered
related: ["[[概念]]"]
---
# 問題本身(用問句)

為什麼重要、目前知道什麼、卡在哪。回答後連到答案筆記並改 `status: answered`。
```

## log

按日期的流水帳(`2026-01-15`),只做時間序記錄,不放知識。要留下來的結論搬進原子筆記並連回這一天。
