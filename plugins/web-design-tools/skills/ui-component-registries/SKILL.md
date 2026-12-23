---
name: ui-component-registries
description: Find, preview and install ready-made animated React UI components and effects (text effects, animated backgrounds, micro-interactions, cards, buttons) from shadcn-compatible registries such as React Bits, Aceternity UI, Motion Primitives, Cult UI and Animate UI, using the shadcn CLI. Use when the user wants a specific effect or "make it feel more premium" on a React/Next.js + Tailwind site, pastes a link to a component or effect they like, or asks which animation library to use. Covers search, view, dry-run, install, license and paid-tier pitfalls, and reduced-motion. （繁中觸發詞：現成的動畫元件、文字特效、動態背景、微互動、按鈕動畫、質感元件、React Bits、Aceternity、Motion Primitives、Cult UI、Animate UI、把這個效果加進網站、shadcn registry。）
---

# 現成 UI 動畫元件(shadcn registry)

與其用文字跟 AI 描述一個動畫效果,不如直接安裝現成、已調好的元件。
這個 skill 教你怎麼從 shadcn 相容的 registry **搜尋、預覽、安裝**元件,以及要避開的授權與付費陷阱。
**本 skill 不含任何第三方元件原始碼**,元件一律安裝時才從原站抓。

## 前提

- 專案是 **React**(Next.js、Vite 等)。這些庫都是 React 元件;Vue、Svelte、純 HTML 專案不能直接裝,只能參考效果自己重寫,並明說「不是原版」。
- 有 Tailwind。專案裡要有 `components.json` 與 `tsconfig.json`(含 `@/*` 路徑別名)。沒有就先:

```bash
npx shadcn@latest init
```

## 流程

1. **搜尋**(`@命名空間` 不用先設定,CLI 內建已知 registry):

```bash
npx shadcn@latest search @react-bits -q "aurora"
npx shadcn@latest search @motion-primitives
```

2. **看內容**(會印出完整原始碼與依賴,裝之前先看):

```bash
npx shadcn@latest view @react-bits/Aurora-TS-TW
```

3. **預覽會改什麼**(新增哪些檔、裝哪些套件、改哪些 CSS):

```bash
npx shadcn@latest add @motion-primitives/border-trail --dry-run
```

4. **安裝**:拿掉 `--dry-run`。裝完檢查:新增的依賴(`motion`、`three`、`gsap` 等)、檔案頂端的 `'use client'`、有沒有改到你的全域 CSS。
5. **驗收**:在瀏覽器實際看。有 `playwright-cli` 就用它截圖;效果在手機寬度、深色模式、`prefers-reduced-motion` 下都要檢查。

可選:`npx shadcn@latest mcp init --client claude` 讓 agent 直接用 shadcn 的 MCP 搜尋與安裝。

## 已知 registry(2026-12-23 從 shadcn 目錄與各站實測)

| 命名空間 | 網站 | 項目數 | 授權 | 備註 |
|---|---|---|---|---|
| `@react-bits` | reactbits.dev | 約 1366 | MIT + **Commons Clause** | 文字特效、動態背景、互動元件。項目名帶變體 `<名稱>-<JS\|TS>-<CSS\|TW>`;用 TypeScript + Tailwind 就選 `-TS-TW`。另有付費 Pro,需要授權金鑰 |
| `@aceternity` | ui.aceternity.com | 約 325 | **未確認**(有獨立的 Pro 授權頁) | 質感網頁元件;有付費 Pro 層(一份第三方整理說目錄以 Pro 居多,我沒有逐項核對)。shadcn 目錄的健康度顯示部分項目驗證失敗,裝不起來時換別的 |
| `@motion-primitives` | motion-primitives.com | 33 | MIT(依其 README) | 微互動動畫,量少而精。依賴 `motion` |
| `@cult-ui` | cult-ui.com | 約 307 | MIT(其 `LICENSE`) | 有創意的互動元件。另有付費 Pro,需要 API key |
| `@animate-ui` | animate-ui.com | 約 789 | MIT + **Commons Clause** | 內建動畫的元件與動畫圖示 |

項目數與授權會變。裝之前以各站與其 `LICENSE` 為準。

## 授權與付費

- **Commons Clause**(React Bits、Animate UI):允許把元件用在你自己的應用、網站或產品,**不允許把軟體本身拿去販售**。拿來做客戶網站或自己的產品通常沒問題;把元件重新包裝成元件庫、模板包再賣就不行。這不是法律意見,有疑慮請使用者自己讀 `LICENSE`。
- **付費層**(React Bits Pro、Aceternity Pro、Cult UI Pro):要授權金鑰。**不要要求使用者把金鑰貼進對話,也不要寫進任何會提交的檔案**,放 `.env.local`,並確認它在 `.gitignore` 裡。沒有金鑰就只用免費項目,並告訴使用者哪些要付費。
- 不要把這些庫的元件原始碼複製進別人的 repo 當作「自己的元件庫」。安裝到使用者自己的專案是它們設計的用法。

## 使用者貼來一個連結或效果名稱

1. 從 URL 或名稱判斷是哪個站、哪個元件(例如 `reactbits.dev/text-animations/split-text` 對應 `SplitText`)。
2. 用 `search` 找對應項目;名稱不一致時多試幾個關鍵字。
3. **找不到就說找不到**。不要憑空重寫一個「類似的」然後說是那個元件。要自己重寫時明說是自行實作。
4. 找到後照上面流程:`view`、`--dry-run`、再裝。

## 品質提醒

- **少即是多**:一頁最多一兩個醒目特效。每個區塊都加動畫會讓整頁看起來像模板。
- 一律支援 `prefers-reduced-motion`:元件沒做的,自己加降級(關動畫或換成靜態)。
- WebGL / shader 背景(aurora、particles 等)很吃效能,手機與低階裝置要測;必要時在小螢幕換成靜態背景。
- 裝進來的是**你的程式碼**:要依專案的設計 token(色彩、字型、圓角)調整,不要原封不動留著預設樣式。
- 同一頁混用多個庫時,注意動畫庫版本衝突(`motion` 與舊的 `framer-motion`)。

## 沒有收錄的

- **Skillry**(skillry.dev):付費的 skill 市集(各來源對價格說法不一),不是 shadcn registry;我們沒有驗證其內容與授權,不納入。
- **Libraries.dev**:沒能確認它是什麼、提供什麼,不納入。
