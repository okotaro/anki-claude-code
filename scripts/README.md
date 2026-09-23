# scripts

英単語デッキを数百〜数千件まとめて編集するための Python スクリプト。Claude の MCP ツール（`mcp__anki__*`）と同じ Anki MCP サーバー（`.mcp.json` の `http://127.0.0.1:3141/`）に直接つなぐので、大量のノートIDを会話に流さずに済む。Anki を起動したまま、repo のルートで実行する。

```
uv run --no-project python scripts/<script>.py ...
```

標準ライブラリだけで動くので、`uv` がなければ `python` でそのまま実行してもよい。

| スクリプト | 用途 |
|---|---|
| `anki_mcp.py` | MCP クライアント（`call`, `find_all`, `notes_fields`, `count`）。他のスクリプトはこれを読み込んで使う |
| `status.py` | 補完の残り件数と、解除待ちのリーチの件数を表示する |
| `fetch_batch.py <query> <out.json> [--limit N]` | 次に補完するノートを ID 順に取り出し、一覧を表示して JSON に保存する |
| `fill_fields.py <fill.json> [--tag T]` | Example / Related / Notes を書き込む。空のフィールドだけに書き、既存の内容は上書きしない |
| `release_leeches.py [--limit 100] [--dry-run]` | 補完済みで一時停止中のリーチを解除し、期日を7日間に分散させ、`leech` タグを外す |

## 補完の流れ（skill `anki-eitango` の補完モード）

1. `status.py` で残りを確認する。
2. `fetch_batch.py '"deck:英単語" tag:SVL12000 Example: -is:suspended prop:due<=7' tmp/batch.json` で次の100件を取り出す。
3. Claude が `{ "<note id>": ["Example", "Related", "Notes"], ... }` の形で `tmp/fill.json` を書く。
4. `fill_fields.py tmp/fill.json` で書き込む。

作業用の JSON は `tmp/`（`.gitignore` 済み）か、Claude の scratchpad に置く。
