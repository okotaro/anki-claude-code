# Anki 設定

Anki 側の設定のスナップショット。Anki 上で変更したら、ここも更新してコミットする。

```
anki/
├── decks/英単語.json                  デッキとオプションプリセット
└── note-types/英単語-v202609/
    ├── note-type.json                 フィールド（順序・説明）とテンプレート一覧
    ├── front.html                     カード 1 の表面
    ├── back.html                      カード 1 の裏面
    └── style.css                      共通スタイル
```

## メモ

- 1枚目のフィールド `ID` はノートの恒久キー。Anki の重複チェックは1枚目のフィールドを見るため、単語の重複は `Target` で手動チェックする。
- 音声の自動再生はデッキオプションでオフ。表裏どちらにも `{{Audio}}` があるのは意図通り（手動再生）。
- プリセット `Default` は `Default` デッキと共有している。
- `decks/英単語.json` の `audio.autoplay` は Anki MCP から取得できないため手で記録している。それ以外の値は Anki MCP（`model_templates` / `model_styling` / `model_field_names` / `get_fsrs_params`）から取得したもの。
- テンプレートやフィールドを変更するとノートタイプのスキーマが変わり、次回同期が一方向のフル同期になることがある。
