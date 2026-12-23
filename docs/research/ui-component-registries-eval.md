# 7 個網頁動畫/元件工具評估記錄

日期:2026-12-23。起因:使用者貼了一篇社群貼文,列出 7 個讓網站更有質感的工具:React Bits、Skillry、Aceternity UI、Motion Primitives、Cult UI、Animate UI、Libraries dot dev。

## 結論

這 7 個都是**網站或元件庫**,不是 Claude plugin 或 skill,沒有可以外部參照或 vendored 的 plugin 本體。實際能整合的是**使用它們的流程**,所以自製一個 skill:`web-design-tools/skills/ui-component-registries`,教 agent 用 shadcn CLI 搜尋、預覽、安裝這些元件。skill 不含任何第三方元件原始碼。

| 項目 | 處理 | 原因 |
|---|---|---|
| React Bits | 納入 skill | shadcn registry `@react-bits`;MIT + Commons Clause;有付費 Pro |
| Aceternity UI | 納入 skill | `@aceternity`;免費元件的授權沒有查到,有付費 Pro 與獨立授權頁 |
| Motion Primitives | 納入 skill | `@motion-primitives`,33 項;MIT(依其 README) |
| Cult UI | 納入 skill | `@cult-ui`;MIT(其 `LICENSE`);有付費 Pro |
| Animate UI | 納入 skill | `@animate-ui`;MIT + Commons Clause |
| Skillry | 不納入 | 付費的 skill 市集(各來源對價格說法不一),不是 shadcn registry;沒有驗證內容與授權 |
| Libraries dot dev | 不納入 | 搜尋找不到這個站,無法確認它是什麼 |

## 實測(2026-12-23)

- shadcn 官方 registry 目錄(`https://ui.shadcn.com/r/registries.json`,673 個 registry)確認有 `@react-bits`(1366 項)、`@aceternity`(325)、`@motion-primitives`(33)、`@cult-ui`(307)、`@animate-ui`(789)。Aceternity 在該目錄的健康度為 degraded(部分項目驗證失敗)。
- `npx shadcn@latest`(4.24.1)在空專案下實測:
  - `search @react-bits -q aurora`:找到 474 項;項目名帶變體 `<名稱>-<JS|TS>-<CSS|TW>`。
  - `search @motion-primitives`、`search @aceternity|@cult-ui|@animate-ui -q button`:都有結果。
  - `view @react-bits/Aurora-TS-TW`:印出完整原始碼。
  - `add @motion-primitives/border-trail --dry-run`:需要專案有 `tsconfig.json`(否則報 `Failed to load tsconfig.json`);有的話列出會新增 `src/components/ui/border-trail.tsx`、依賴 `motion`、更新 CSS。
  - `mcp init` 子命令存在。
- 授權(直接讀 GitHub 上的檔案):
  - React Bits `LICENSE.md`:「MIT + Commons Clause License Condition v1.0」。
  - Animate UI `LICENSE`:「MIT + Commons Clause License Condition」。
  - Cult UI `LICENSE`:MIT。
  - Motion Primitives:README 寫 MIT,但 `main` 分支沒有 `LICENSE` 或 `LICENSE.md` 檔(我試了 3 個檔名都 404)。
  - Aceternity UI:只找到 Pro 授權頁的摘要,免費元件的授權沒有查到。

## 沒做到的

- 沒有實際把任何元件裝進專案並渲染檢查,只做到 `search`、`view`、`add --dry-run`。
- 沒有測 React Bits Pro、Aceternity Pro、Cult UI Pro 的付費安裝流程(沒有授權金鑰)。
- 付費層的細節(需要授權金鑰)來自這些站的文件摘要,沒有實際安裝驗證。
- Commons Clause 的白話說明不是法律意見。
