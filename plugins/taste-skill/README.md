# taste-skill(精簡版)

> 幫 agent 設計有質感的**公司網站、產品頁與作品集**,用真實照片、版面系統與瀏覽器檢查閘把關。
> 原作 [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)(MIT),本 repo 收錄 **v2.5.1 的精簡版**。

## 內含

| 類型 | 名稱 | 用途 |
|---|---|---|
| skill | `taste-skill`(frontmatter 名 `design-taste-frontend`) | 建出符合 brief 的網站:版面、真實照片或授權的替代照片、一個開場動作與一兩個「被安排的」時刻。完成前由 `scripts/gate.mjs` 在真實瀏覽器中檢查 1440 與 390 寬度。附腳本(`start.mjs`、`gate.mjs`、`photos.mjs`、`icons.mjs`、`consistency.mjs`…)與素材(版型、圖庫照片、動效、字型、icon)。 |

SKILL.md 的 `Stop` hook 會執行 `scripts/gate.mjs`。這是上游的設計,這裡沒有改。

## 為什麼是 2.5.1,不是 2.6

- 上游 **2.6.0** 的 tag 檢出 127 MB、git pack 94 MiB;之後 main 的 HEAD 檢出 228 MB、pack 97 MiB。
- **2.5.1** 檢出 41 MB、pack 約 28.6 MiB。
- 安裝 `agent-essentials` 時會 clone 相依,2.6 的體積在慢網路會超過 120 秒,整個安裝失敗(見 `docs/research/taste-skill-slim.md`)。
- 2.6 的新功能:寫產品文案時找一個具體事實、按鈕新互動(`Pick your inks`、`Play the beat`)、名稱與產品視角從允許樣本抽取(`--pool`)、新專案用的「精簡設計包與離線示範」。這些**都沒有**收進來。
- 2.6 另外的 `taste-copywriting` skill 也沒收。

## 精簡了什麼(相對上游 2.5.1)

| 項目 | 上游 2.5.1 | 這裡 |
|---|---|---|
| 圖庫照片 `assets/photos/img/` | 每張最多 4 種尺寸(1200、1600、1800、2400px),66 個檔 | **每張只留 1200px**,37 個較大尺寸檔拿掉 |
| `assets/photos/photos.json` | 列出所有尺寸 | 只列 1200px |
| 目錄大小 | 約 40 MB(skills) | 約 31 MB |

沒有改任何版型、腳本或文字。引用的大尺寸照片沒有被任何模板使用(實測:模板 0 處引用),所以刪掉不會產生壞連結。
icon 示範頁 `assets/icons/demo/` 與 `demo.html` **保留**,因為 `references/icons.md` 與兩個示範頁會引用它。

取捨:照片解析度上限是 1200px。需要更大的圖,照 `photos.json` 裡每張照片的 `url`、`page` 欄位到原站取得。

## 驗證

- 上游 2.5.1 的 3 支測試:`text-encoding.mjs` 與 `frontmatter.mjs`(需要 `yaml` 套件)在精簡版通過。`kit-clean.mjs` 需要 Chrome 且超過 280 秒,**沒有在精簡版重跑**。
- 精簡版的 skill 內所有相對連結與上游相同(用 `deadrefs` 腳本比對,缺的連結集合完全一樣,0 個新增)。
- 隔離設定下安裝 `agent-essentials` 成功,不再 clone 上游。`gate.mjs --help`、`start.mjs --help`、`photos.mjs pick` 與 `photos.mjs fetch` 正常。
- **沒有**用 agent 實際跑完一次「做網站」流程,也沒有人工看 gate 在真實瀏覽器裡的結果。

## 怎麼更新

建置腳本 [`docs/research/taste-skill-slim/slim_taste_skill.py`](../../docs/research/taste-skill-slim/slim_taste_skill.py) 會從上游 checkout 重新產生 `skills/`:

```bash
git clone --branch v2.5.1 --depth 1 https://github.com/Leonxlnx/taste-skill /tmp/taste-skill-upstream
python3 docs/research/taste-skill-slim/slim_taste_skill.py /tmp/taste-skill-upstream /tmp/taste-skill-slim
# 再把 /tmp/taste-skill-slim/skills 與 LICENSE 覆蓋進 plugins/taste-skill/,plugin.json 與本 README 手動維護
```

## 收錄來源與授權

| | |
|---|---|
| 原作者 | Leonxlnx |
| 原 repo | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill),tag `v2.5.1`(commit `f6b7657`,2026-11-07) |
| 授權 | MIT(`LICENSE` 隨附) |
| 圖庫照片 | Unsplash License、CC0 或公有領域標記;逐張出處在 `assets/photos/photos.json` |
| 字型 | SIL OFL 1.1(各字型資料夾的 `OFL.txt` 隨附) |

## 安裝

```bash
claude plugin marketplace add shooter2062424/ai-grocery   # 已加過改用:claude plugin marketplace update ai-grocery
claude plugin install taste-skill@ai-grocery
```

裝 `agent-essentials` 的話這個 plugin 會被當相依一起帶進來。
