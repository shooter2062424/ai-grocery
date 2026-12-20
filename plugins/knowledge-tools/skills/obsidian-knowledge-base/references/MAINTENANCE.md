# 維護與定期檢查

## 每次整理後

```bash
V=${CLAUDE_PLUGIN_ROOT}/skills/obsidian-knowledge-base/scripts/vault_tools.py
python3 $V lint <庫> --require type,created
```

| lint 項目 | 等級 | 怎麼處理 |
|---|---|---|
| `duplicate_names` | error | 同檔名會讓連結指向不明。改名或合併,**不要靠資料夾區分** |
| `unquoted_wikilink_in_frontmatter` | error | 給 frontmatter 裡的 `[[...]]` 加引號 |
| `bad_characters_in_name` | error | 改檔名(用 `rename`),拿掉 `# ^ [ ] | \ / : * ? " < >` |
| `missing_frontmatter` | error | 補上 `--require` 指定的欄位 |
| `unresolved_links` | warning | 有價值就建 stub;拼錯就修;沒價值就移除連結 |
| `orphans` | warning | 加到某個 MOC,或從相關筆記連過去,或確認它不需要而刪 |
| `dead_ends` | warning | 補內文連結或 `related`。source 筆記可以沒有連出 |
| `not_linked_from_any_moc` | warning | 加進適當的 MOC |
| `contradicts_not_reciprocal` | warning | A 寫了 `contradicts: B`,B 也要寫回 A |
| `superseded_without_replacement` | warning | 標了 `status: superseded` 的筆記,要有新筆記用 `supersedes` 指向它 |

## 改名、合併、刪除

```bash
python3 $V backlinks <庫> "舊名"                    # 先看誰連到
python3 $V rename <庫> "舊名" "新名"                # 預覽
python3 $V rename <庫> "舊名" "新名" --apply        # 執行:改檔名並重寫所有連結
python3 $V rename <庫> "舊名" "新名" --apply --plain  # 連結直接寫 [[新名]],不保留舊顯示文字
```

- 預設會把 `[[舊名]]` 改成 `[[新名|舊名]]`,讓讀起來的句子不變。
- 刪除前一定先看 `backlinks`;有人連到就先改連結或留一則轉址說明。
- 合併:內容併入保留的那則,來源合併,舊名加入 `aliases`,再 `rename`/改連結。

## 定期(每季或每次大量匯入後)

1. 跑 `lint`,warnings 歸零或逐項說明。
2. 找過期:`updated` 很久且 `status: stable` 的,重新檢視;被新來源推翻的標 `superseded`。
3. 找未回答的 `type: question`,看有沒有新資料能回答。
4. 看 MOC 是否太長(約 25 條以上就拆)或有孤立的主題沒有 MOC。
5. 檢查 `contradicts` 是否仍然成立。

## 注意

- 腳本只讀寫 `.md` 與檔名,不改 `.obsidian/`、`.git/`、`.trash/`。
- 腳本用最小的 YAML 解析器,只認得 `key: value`、`key: [a, b]`、`key:` 加 `- item` 列表;更複雜的 frontmatter 結構(巢狀 map)會被略過,不會報錯。
- 重新命名只改 wikilink,不改 `[文字](檔名.md)` 這種 markdown 連結。庫用 markdown 連結時,rename 後要自己檢查。
