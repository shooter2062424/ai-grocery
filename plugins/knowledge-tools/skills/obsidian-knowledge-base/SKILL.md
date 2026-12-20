---
name: obsidian-knowledge-base
description: Organize notes, documents, transcripts or research into a linked, Obsidian-style knowledge base made of plain markdown files - atomic notes, wikilinks, frontmatter properties, maps of content (MOC), source notes, and explicit handling of conflicting claims. Works on any folder; Obsidian does not need to be installed. Includes a lint/backlinks/rename script. Use when the user asks to build, import into, restructure, clean up or audit a knowledge base, vault, second brain, zettelkasten or wiki, to "link my notes", to turn a pile of documents into connected notes, or to make output "Obsidian-compatible". （繁中觸發詞：整理知識庫、建立 Obsidian 知識庫、筆記連結、雙向連結、wikilink、MOC、卡片盒筆記、第二大腦、把一堆資料整理成互相連結的筆記、知識衝突、孤兒筆記、檢查連結。）
---

# Obsidian 風格知識庫整理

把一堆資料(文件、逐字稿、網頁摘錄、研究)整理成**互相連結的 markdown 筆記**。
重點是**知識的連結結構**,不是 Obsidian 這個程式。沒有裝 Obsidian 也照做:產出的就是一般資料夾加 `.md` 檔,日後用 Obsidian 打開會直接是完整的圖譜。

進階語法(callout、embed、Bases、Canvas)不在這裡。使用者有裝 `obsidian` plugin 時,語法細節交給它的 `obsidian-markdown`、`obsidian-bases`、`json-canvas`;沒裝就只用下面「語法最小集」。

## 核心原則

1. **一則筆記一個想法**(atomic)。能用一句話說出它的主張或定義。太長就拆。
2. **連結比資料夾重要**。資料夾只管粗分類,知識關係靠連結。連結寫在句子裡,讓讀的人知道**為什麼**相關。
3. **來源與結論分開**。原始資料放 `sources/`,一律不改;結論寫進自己的筆記,並連回來源。
4. **衝突不覆蓋**。兩個說法矛盾時兩個都留,各自附來源與日期,再用 `contradicts` / `supersedes` 連起來(見 [CONFLICTS.md](references/CONFLICTS.md))。
5. **每則筆記都有入口**。至少被一個 MOC 或其他筆記連到;沒人連的筆記等於不存在。
6. **可重複檢查**。整理完跑 `vault_tools.py lint`,用數字驗收,不要憑感覺說「整理好了」。

## 語法最小集(純 markdown + wikilink)

```markdown
[[筆記名]]               連到筆記(依檔名解析,不分大小寫)
[[筆記名|顯示文字]]       自訂顯示文字
[[筆記名#標題]]          連到標題
[[筆記名#^區塊id]]       連到區塊(段落結尾加 ^區塊id)
![[筆記名]]              嵌入整則筆記;![[圖.png]] 嵌入附件
#標籤  #巢狀/標籤        行內標籤
```

- frontmatter 放在檔案最前面,用 `---` 包起來。**frontmatter 裡的連結一定要加引號**:`related: "[[DNS]]"`。不加引號會被當成巢狀 list,不是連結。
- 連結**依檔名**解析,不是依 `aliases`。要用別名顯示就寫 `[[筆記名|別名]]`。
- 程式碼區塊與行內程式碼裡的 `[[...]]` 不算連結。

## 流程

### 0. 先看環境
- 目標資料夾已有 `.obsidian/app.json`?有就**只讀不改**:`useMarkdownLinks` 為 `true` 表示該庫用 `[文字](檔名.md)` 而不是 wikilink;`newLinkFormat`、`attachmentFolderPath` 同理。沒有就用預設:wikilink、最短路徑。
- 已有的庫:先 `lint` 看現況,沿用它的資料夾與命名習慣,**不要重排別人的庫**。
- 新庫的預設結構(淺,不超過兩層):

```
inbox/        還沒處理的東西
sources/      原始資料,每份一則 source 筆記,不改
notes/        概念、實體、決策、問題;全部放平,不再分子資料夾
mocs/         地圖筆記(MOC)
attachments/  圖片、PDF
```

### 1. 盤點(intake)
列出所有輸入檔與大小。決定每份資料的 **source 筆記**。一次只處理一批,大批資料分批做,每批跑一次 `lint`。

### 2. 建 source 筆記
每份原始資料一則 `type: source`,記錄:出處(URL/檔名/日期)、作者、一段摘要、原檔連結。範本見 [NOTE-TYPES.md](references/NOTE-TYPES.md)。

### 3. 抽出原子筆記
從每份來源抽出**概念、實體(人/組織/工具)、主張、決策、未解問題**,各一則。
- 先**搜尋既有筆記**(檔名、`aliases`、關鍵字)。已存在就補充並加上新來源,**不要建重複的**。
- 命名見下節。frontmatter 欄位見 [NOTE-TYPES.md](references/NOTE-TYPES.md)。
- 每個主張寫上 `sources:`。抽不出來源的內容標 `confidence: low`。

### 4. 連結
依 [LINKING.md](references/LINKING.md):
- **內文連結**:第一次提到另一則筆記的地方就連,句子要說明關係(「因為 [[X]],所以…」)。
- **屬性連結**:`up`(所屬 MOC)、`related`、`sources`、`supersedes`、`contradicts`。
- 找不到對應筆記的概念:有價值就建 `status: stub` 的空殼筆記,沒價值就不要連。
- 每則筆記至少 2 條連出、1 條連入。

### 5. 建 MOC(地圖筆記)
每個主題一則 `type: moc`,列出該主題的筆記並用一兩句話分組說明。一則 MOC 超過約 25 條就拆子 MOC,並用 `up` 連成階層。庫要有一個總入口 MOC(`Home`)。範本見 [LINKING.md](references/LINKING.md)。

### 6. 驗收
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/obsidian-knowledge-base/scripts/vault_tools.py lint <庫路徑> --require type,created
```
- **errors 必須歸零**:重複檔名、frontmatter 裡沒加引號的連結、檔名含會破壞連結的字元(`# ^ [ ] | \ / : * ? " < >`)、缺必要欄位。
- **warnings 逐項處理**:`unresolved_links`(要建的筆記,或拼錯)、`orphans`(沒人連入)、`dead_ends`(沒連出)、`not_linked_from_any_moc`。
- 回報時附上 lint 的數字,以及你**沒處理**的項目與原因。

### 7. 維護
- **改名**:用 `vault_tools.py rename <庫> <舊名> <新名>`(預設只預覽,確認後加 `--apply`)。它會改檔名並重寫所有指向它的連結,保留原本顯示的文字。不要只改檔名。
- **查誰連到這則**:`vault_tools.py backlinks <庫> <筆記名>`。刪除或合併筆記前先查。
- **合併重複筆記**:保留較完整的一則,把另一則的內容併入,來源合併;舊檔名留在 `aliases`,並把指向舊檔的連結改指新檔。
- **過期**:`updated` 很久、或被新來源推翻的筆記,標 `status: stale` 或 `superseded`,不要刪。

## 命名

- 檔名就是筆記標題,**全庫唯一**,用使用者的語言。
- 名詞片語,單數,不加日期或序號(日期放 frontmatter)。概念筆記可用「主張句」當標題(例:`快取失效是最難的兩件事之一`)。
- 不含 `# ^ [ ] | \ / : * ? " < >`,不以句點結尾。
- 同名不同意義:加括號限定,`Mercury (planet)`、`Mercury (element)`,不要用資料夾區分。

## 不要做

- 不要把整份來源貼進筆記。摘要加連結就好。
- 不要為了「看起來連結很多」亂連。連結要有關係可說。
- 不要用標籤取代連結。標籤適合**狀態與粗分類**(`#draft`),不適合表達知識關係。
- 不要在 `notes/` 底下開深層子資料夾。
- 不要改 `sources/` 裡的原始資料,也不要改 `.obsidian/`。
