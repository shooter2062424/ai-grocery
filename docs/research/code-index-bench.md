# 程式碼索引類 plugin 評估與實驗記錄

日期:2026-11-15。評估對象是使用者提供的四個 repo。篩選標準由使用者指定:

- Agent 類要通用,不是特定領域。
- 資料庫類要「快」且「索引小」,要撐得住公司級(數 GB)程式碼,不能膨脹到無法使用。
- 必須支援 C、C++、Python、C#、Rust、JavaScript、TypeScript、Perl。

## 結論

| repo | 結論 | 是否實測 | 主要原因 |
|---|---|---|---|
| [DeusData/codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp) | **已加入**(獨立選裝) | 是 | 八種語言全過;大型 repo 吃資源,有條件使用 |
| [trailhq/Graft](https://github.com/trailhq/Graft)(現名 Trail-Code) | 不加 | 是 | 不支援 Perl;34MB 的 Rust repo 400 秒跑不完 |
| [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) | 不加 | 否,只讀文件 | 約 300 個領域人設,不是通用 agenting;無 plugin 形式 |
| [calesthio/OpenMontage](https://github.com/calesthio/OpenMontage) | 不加 | 否,只讀文件 | 影片專用;AGPL-3.0;不是 plugin |

## 環境

4 核、15GB RAM、約 20GB 可用磁碟的雲端容器。上游的效能數字是在 Apple M3 Pro 上量的,**不可直接對照**。

- codebase-memory-mcp 0.12.1(npm 安裝),快取目錄用 `CBM_CACHE_DIR` 隔離。
- Graft 0.29.0(npm `@nanonets/graft`,命令是 `graft`),關閉遙測(`DO_NOT_TRACK=1`),在 repo 副本上建圖。
- 量測腳本:[`measure_cbm.py`](code-index-bench/measure_cbm.py)、[`measure_graft.py`](code-index-bench/measure_graft.py)。每 0.5 秒讀 `/proc` 加總相關進程的 RSS 取尖峰;保護條件是 RSS 超過 12GB、剩餘磁碟低於 4GB 或超過 570 秒就中止。

## 實驗一:語言覆蓋(codebase-memory-mcp)

| repo | 語言 | 耗時 | 結果 |
|---|---|---|---|
| mojolicious | Perl | 4 秒 | 1455 function、296 method、21 class |
| rust-analyzer | Rust | 15.6 秒 | 38668 節點、231038 條邊 |
| CleanArchitecture | C# | 3 秒 | 類別與 handler 正確解析 |
| fmt | C++ | 6.5 秒 | 1719 function、871 class |
| jq | C | 3.5 秒 | 706 function |
| requests | Python | 3 秒 | 202 function、101 class |
| got | TypeScript | 3.5 秒 | 573 function、29 class |
| express | JavaScript | 2.5 秒 | 154 function |

只確認各語言有建出符號,**沒有驗證跨檔呼叫解析的正確率**。`trace_path` 試了一次(`dma_fence_signal`),回 `function not found`,不確定是名稱不對還是 fast 模式的限制。

## 實驗二:規模(codebase-memory-mcp)

| repo | 原始碼 | 模式 | 耗時 | 尖峰 RSS | 索引檔 | 結果 |
|---|---|---|---|---|---|---|
| rust-analyzer | 34MB | 預設 | 15 秒 | 約 600MB | 312MB | 完成 |
| Roslyn(C#) | 548MB、3.5 萬檔 | 預設 | 275 秒 | 4.9GB | 3.9GB | 完成,40 萬節點、334 萬條邊 |
| Linux 全量 | 1.9GB、9.7 萬檔 | 預設 | 333 秒 | 5.1GB | 無 | 工具自己停止:`over_memory_budget`(預算 4021MB),建議 6032MB |
| Linux 全量 | 同上 | 預算 10GB | 570 秒 | 12GB 以上 | 無 | 我中止 |
| Linux 全量 | 同上 | `fast`、預算 10GB | 570 秒 | 12GB | 無 | 我中止 |
| C 子集(Linux 的 drivers/gpu、net、media) | 855MB、1.9 萬檔 | 預設 | 249 秒 | 12GB 以上 | 無 | 我中止,預算機制沒有攔下 |
| 同上 | 同上 | `fast` | 222 秒 | 4.1GB | 3.4GB | 完成,69 萬節點、267 萬條邊 |

觀察:

- 索引檔約為原始碼的 4 到 9 倍(fast 模式約 4 倍,預設模式約 7 到 9 倍)。記憶體與磁碟隨原始碼線性成長,不是指數,但係數很大。
- 上游宣稱 Linux 全量索引 3 分鐘,在這台 4 核機器上沒有重現。
- 855MB 的 C 在 `fast` 模式下查詢每次約 1.5 到 1.8 秒(含啟動進程時間,不是純查詢延遲)。
- 855MB 的 C 預設模式沒被記憶體預算攔下,原因沒追查。

## 實驗三:C 語言索引粒度(codebase-memory-mcp)

測試檔:[`ctest_demo.c`](code-index-bench/ctest_demo.c)、[`ctest_config.h`](code-index-bench/ctest_config.h)。包含 `#define` 常數、函式型 macro、`#ifdef/#elif`、`static const`、`enum`、`struct/union`、`if/else`。索引結果 28 節點、36 條邊。

| C 元素 | 結果 |
|---|---|
| `#define`、函式型 macro(含標頭) | 有,`Macro` 節點,附行號 |
| `static const`、全域變數 | 有,`Variable` 節點 |
| `enum`、列舉值、`struct`、`union`、欄位 | 有 |
| `#include` | 有,`IMPORTS` 邊 |
| 函式呼叫鏈 | 有,3 條 `CALLS` 邊 |
| `#ifdef/#elif` 分支 | **只留一個**:兩個 `compute` 只留 `#else` 版,三個 `platform_id` 只留最後一個 |
| macro 使用處 | **沒有連結**:`SQUARE`、`LOG` 的 inbound 呼叫者為 0 |
| 常數使用處 | 只有 `static const` 的 `RETRY_LIMIT` 有 `USAGE` 邊;macro 常數沒有 |
| `if/else` | 不建節點,只在函式原始碼裡 |

## 實驗四:Graft

| repo | 語言 | 耗時 | 尖峰 RSS | 輸出 |
|---|---|---|---|---|
| requests | Python | 1.2 秒 | 129MB | 2.8MB |
| got | TS/JS | 3.6 秒 | 200MB | 7.4MB |
| express | JS | 1.2 秒 | 132MB | 2.3MB |
| fmt | C++ | 3.6 秒 | 230MB | 9.3MB |
| jq | C | 2 秒 | 182MB | 2.9MB |
| CleanArchitecture | C# | 1.6 秒 | 178MB | 4.1MB |
| mojolicious | Perl | 1.2 秒 | 137MB | 1.7MB |
| rust-analyzer | Rust | **400 秒後中止** | 848MB | 92MB,未完成 |

- **Perl 被略過:** mojolicious 有 151 個 `.pm`,只建了 9 個 JS 檔。README 也寫「不在清單內的語言會被略過」。
- **C:** `#ifdef` 的各分支都留下(`compute` 兩個、`platform_id` 三個),這點比 codebase-memory 好;但沒有 `#define`、`static const`、全域變數、`union`,只有函式與型別,同一檔 11 節點、2 條邊。
- **Rust 超時:** 卡在哪一步沒有追查。
- 輸出是 `graft/` 資料夾的 markdown 卡片。
- 上游圖說的「最多省 4 倍」是上游自己的數字;README 實測是成本低 32%、時間少 60%(162 次執行,兩個 repo)。我沒有重現這些數字。

## 限制與未驗證

- 每個條件只跑一次,沒有重複。
- 沒有驗證跨檔呼叫解析的正確率,也沒有驗證上游的 token 節省宣稱。
- Agency Agents、OpenMontage 只讀了 README、manifest 與授權,沒有安裝或執行。
- 測試機器比上游基準機器弱,絕對數字不可直接比較。

## 整合決定

codebase-memory 以 `git-subdir` 外部參照、獨立選裝加入。上游 `v0.12.1` 的 git tag 還沒有 `plugin/` 目錄(實測安裝失敗:`Subdirectory 'plugin' not found ... (ref: v0.12.1)`),所以改釘 commit `cdfdf26`。README 已標明大型 repo 的限制。
