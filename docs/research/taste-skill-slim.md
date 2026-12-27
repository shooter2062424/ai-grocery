# taste-skill 精簡版:為什麼、怎麼做、驗證結果

> **目前收錄的是 v2.5.1 精簡版**(commit 0196501,取代先前的 2.6 精簡版)。
> 2.5.1:tag 檢出 41 MB、pack 28.6 MiB;精簡後約 31 MB。只收 `taste-skill`,不收 2.6 的 `taste-copywriting`。
> 圖庫照片只留 1200px(拿掉 37 個未被模板引用的大尺寸檔),`icons/demo` 保留。
> 下面「2.6 精簡版」的段落是換版前的紀錄,數字與結論仍對應 2.6。

日期:2026-12-27。起因:另一個 session 回報 `PowerfullComputer` 的設定腳本在安裝 `agent-essentials` 時失敗,git clone `Leonxlnx/taste-skill` 超過 120 秒。使用者決定:taste skill 仍要能裝,把它併進本 repo 並精簡。

## 問題

- taste-skill 是 `agent-essentials` 的相依(外部參照)。它是所有外部相依裡最大的一包:`git clone --depth 1` 的 pack **97 MiB**、檢出 228 MB;其他 6 個外部相依的檢出大小各 0.3 到 42 MB(我沒有逐一量它們的 pack)。
- 上游在 2.6 之後變大:v2.5.1 的 pack 是 28.6 MiB,v2.6.0 是 94 MiB,2026-12-26 的 HEAD(`033b4aa`)是 97 MiB。使用者記得它沒那麼大,指的應該是 2.5 一代。
- 安裝中途失敗後,`agent-essentials` 與先裝好的相依會被標成已安裝,其餘相依沒裝;再跑一次 `install` 只回「already installed」,不會補齊(實測,見另一份回報)。

## 作法

vendored 進 `plugins/taste-skill/`,同名,所以 `agent-essentials` 的相依宣告不用改。精簡由 [`taste-skill-slim/slim_taste_skill.py`](taste-skill-slim/slim_taste_skill.py) 從上游 checkout 重現產生:

1. 圖庫照片 `assets/photos/img/` 每張只留 1200px 版(上游每張最多 5 種尺寸,共 537 個檔 66 MB;留 246 個檔 17 MB)。
2. 引用大尺寸照片的版型與示範頁(114 個 HTML、14 個 JSON 清單)改指向 1200px 版:`srcset` 去掉大尺寸候選,`src` 換成 1200px,`width`/`height` 改成**該檔實際尺寸**(從 WebP 標頭讀),清單去重。
3. 照片索引 `photos.json` 只列 1200px。
4. 不收 `assets/icons/demo/` 與 `demo.html`(5.8 MB 示範頁)、repo 根的 `tests/`、`examples/`、`tools/`、多語 README、`CHANGELOG.md`、`install.sh`、`.github`。
5. 兩個 `SKILL.md` 只在 `description` 結尾加一行繁中觸發詞。

結果:git pack **97 MiB → 43.9 MiB**,檢出 228 MB → 68 MB。

為什麼不再往下砍:剩下的 68 MB 是 skill 的執行期素材庫(版型 `sections`、`layout`、`objects`、`scenes`、`exemplars`、動效與字型),腳本與版型會直接讀它們。我沒有逐項證明哪些沒用,不能亂刪。最大一塊是照片(17 MB,已是 WebP)。

## 驗證:用上游自己的 173 支測試做對照

環境:4 核容器,Node 22,沒有可用的 Chrome。每支測試最多 150 秒。腳本:`tests/*.mjs` 逐一以 `node` 執行。

1. **基準**:在**未修改**的上游(`033b4aa`)跑全部:136 支通過,27 支逾時,9 支失敗(缺 `yaml` 套件等)。這 36 支在本環境本來就不能用,不納入比較。
2. **精簡版**:只跑基準中通過的那 136 支。

| 版本 | 結果 |
|---|---|
| 第一次精簡(只刪大尺寸檔,沒改版型) | 132/136。`craft`、`openings`、`scene-roles`、`r16-kit-fixes` 失敗:版型引用已刪的檔,圖片 404 |
| 改寫版型與清單(用算出來的高度) | 133/136,`craft` 仍失敗:算出的 `height` 與檔案實際差 1px |
| `height` 改讀 WebP 標頭 | **133/136**。`craft`、`r16-kit-fixes` 都過了 |

剩下 3 支失敗,原因各自查過:

| 測試 | 原因 | 判斷 |
|---|---|---|
| `scene-roles` | 測試本身寫死去找一個 `-1800.webp` 檔 | 測試的假設,不是 skill 行為 |
| `pack` | 上游對自己 ZIP 的位元組預算(`< 474000`)。我加的繁中觸發詞約 0.3 KB 就超過;**拿掉那兩行,測試通過**(實測) | 上游 CI 的大小上限,與我們無關 |
| `openings` | `camera-push` 開場動畫預期放大 1.2 倍以上,精簡版只放大到 1.07 倍。`openings.js` 依**檔案實際像素**限制放大(程式碼:`size()` 讀 `naturalWidth`),1200px 的圖放大空間比 2400px 小 | **真實的行為差異**,是縮小照片的代價 |

安裝冒煙測試(隔離設定,從 marketplace 安裝 `agent-essentials`):

- 10 個相依都裝起來,沒有 errors,**沒有再 clone `Leonxlnx/taste-skill`**。
- 從安裝後的目錄跑 `style.mjs site "…"` 與 `photos.mjs pick --trade bakery`,正常輸出;`photos.mjs fetch m64480682` 從精簡後的照片庫複製出 300/600/1200px 三檔,頁面圖片重量檢查 PASS。

## 沒驗證到的

- 基準本來就不能用的 36 支(多半要瀏覽器)沒有比較;精簡版在**有 Chrome** 的環境表現沒測。
- 沒有用 agent 實際跑一次完整的「做一個網站」流程,只測了腳本與上游測試。
- 沒有人工檢查改寫後的版型在瀏覽器裡的外觀,只靠上游測試的版面檢查。
- 網路慢的環境能不能因此裝得起來,沒辦法在這裡驗證。pack 從 97 MiB 降到 43.9 MiB,但它現在是 marketplace 本身的一部分,`marketplace add` 要多傳這 43.9 MiB。

## 取捨

- 滿版大圖解析度降到 1200px;`camera-push` 這類依實際像素決定的動畫效果變小。
- 這個 repo 的歷史永遠多 44 MiB。之後上游更新,要重新產生並再提交一次(同樣約 44 MiB 的新物件只在照片或素材變動時才會增加,文字部分 git 會壓縮)。
- 若 44 MiB 仍太大:退一步改 vendored v2.5.1(上游 28.6 MiB,單一 skill),代價是沒有 2.6 的新功能。
