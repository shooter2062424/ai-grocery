# taste-skill(精簡版)

> 幫 agent 設計、檢查**有質感**的網站、landing page、作品集與儀表板,並寫介面文案。
> 原作 [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)(MIT),本 repo 收錄**精簡版**。

## 內含

| 類型 | 名稱 | 用途 |
|---|---|---|
| skill | `taste-skill`(frontmatter 名 `design-taste-frontend`) | 先從 brief 抽出一個設計方向,依序建出版面,最後用本機瀏覽器檢查。附腳本(`style.mjs`、`look.mjs`、`photos.mjs`…)與素材庫(版型、圖庫照片、動效、字型)。需要 Node 22 以上。 |
| skill | `taste-copywriting` | 用白話寫網站與介面文案(landing page、作品集、按鈕、表單、錯誤訊息)。可單獨使用。 |

`taste-skill` 的 frontmatter 帶一個 `Stop` hook,執行 skill 內的 `scripts/gate.mjs`(完成前的檢查)。它是上游設計,這裡沒有改。

## 為什麼是精簡版

上游 v2.6 的 repo 很大:`git clone --depth 1` 要傳 **97 MiB**,檢出 228 MB(v2.5.1 是 28.6 MiB)。
用外部參照的話,裝 `agent-essentials` 時還得另外 clone 這一包;在網路慢的環境,那次 clone 會超過 120 秒而讓整個安裝失敗。
所以改成 vendored 進本 repo,並拿掉執行時用不到或可以縮小的部分:

| 項目 | 上游 | 這裡 |
|---|---|---|
| 圖庫照片 `assets/photos/img/` | 每張最多 5 種尺寸(1200、1600、1800、2144、2400px),共 537 個檔、66 MB | **每張只留 1200px**,246 個檔、17 MB |
| 版型與示範頁裡引用大尺寸照片的地方 | 114 個 HTML、14 個 JSON | 改指向 1200px 版;`srcset` 去掉大尺寸候選,`width`/`height` 依比例縮到 1200 寬 |
| 照片索引 `photos.json` | 列出所有尺寸 | 只列 1200px |
| `assets/icons/demo/`、`demo.html` | 5.8 MB 的 icon 示範頁 | 不收(icon 本身 `index.json`、`icon.css` 與 SVG 都在) |
| `tests/`、`examples/`、`tools/`(repo 根)、多語 README、`CHANGELOG.md`、`install.sh`、`.github` | 約 9 MB | 不收,要看請去上游 |

結果(實測):

| | 上游 v2.6(`--depth 1`) | 本 repo |
|---|---|---|
| git 傳輸(pack) | 97 MiB | **43.9 MiB** |
| 檢出大小 | 228 MB | 68 MB |

**取捨**:照片最大只剩 1200px。需要滿版大圖(bleed)時解析度會比上游低;需要更大的圖,可以照 `assets/photos/photos.json` 每張照片的 `url`、`page` 欄位到原站(Unsplash 或 Wikimedia Commons)取得。我沒有驗證 `photos.mjs fetch` 在本機檔案缺漏時會不會改成下載,不要預設它會。`SKILL.md` 一個字都沒動,只在 `description` 結尾附加一行繁中觸發詞。

## 驗證

用上游自己的測試(`tests/*.mjs`,173 支)做對照:先在**未修改**的上游跑一遍,再在精簡版跑上游原本會過的那些。結果:上游原本會過的 136 支,精簡版過 133 支;其餘 3 支各自查過原因(一支是測試寫死大尺寸檔名、一支是上游 ZIP 的位元組預算、一支是 `camera-push` 開場動畫因照片像素變少而放大較少)。詳見 [`docs/research/taste-skill-slim.md`](../../docs/research/taste-skill-slim.md)。

## 怎麼更新

建置腳本放在 [`docs/research/taste-skill-slim/slim_taste_skill.py`](../../docs/research/taste-skill-slim/slim_taste_skill.py),從上游 checkout 重新產生這個目錄:

```bash
git clone --depth 1 https://github.com/Leonxlnx/taste-skill /tmp/taste-skill-upstream
python3 docs/research/taste-skill-slim/slim_taste_skill.py /tmp/taste-skill-upstream plugins/taste-skill
```

產生後要自己補回 `plugin.json` 的中文說明與這份 README,並重跑上游測試做對照。

## 收錄來源與授權

| | |
|---|---|
| 原作者 | Leonxlnx |
| 原 repo | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill),commit `033b4aa`(2026-12-26),plugin 版本 2.6.0 |
| 授權 | MIT(`LICENSE` 隨附) |
| 圖庫照片 | Unsplash License、CC0 或公有領域標記(逐張出處在 `assets/photos/photos.json` 與各 credits 檔);上游說明只收「不要求頁面署名」的授權 |
| 字型 | SIL OFL 1.1(各字型資料夾的 `OFL.txt` 隨附) |

## 安裝

```bash
claude plugin marketplace add shooter2062424/ai-grocery   # 已加過改用:claude plugin marketplace update ai-grocery
claude plugin install taste-skill@ai-grocery
```

裝 `agent-essentials` 的話這個 plugin 會被當相依一起帶進來。
