---
name: anki-eitango
description: Add English vocabulary cards to the user's Anki deck 「英単語」 using note type 英単語-v202609 — fills meaning, IPA, example, related words, notes, generates pronunciation audio with edge-tts, and assigns IDs. Use this whenever the user gives English words or phrases and wants them in Anki / 単語帳 / 英単語デッキ, e.g. 「この単語をAnkiに追加して」「〇〇をカードにして」「英単語デッキに入れて」, or just pastes a list of English words in this repo, even if they don't say "Anki" explicitly.
---

# 英単語デッキへのカード追加

The user studies English vocabulary in Anki. Each word becomes one note in deck **英単語**, note type **英単語-v202609**, created through the Anki MCP tools (`mcp__anki__*`, load via ToolSearch). The user reads the output in Japanese, so write Japanese in the fields and reply in Japanese.

## Fields and how to fill them

The card back shows Meaning, then `[IPA]`, then Example / Related / Notes sections (each hidden when empty). Front shows Target, the Hint line (only when Hint is filled) and the audio button. Aim for the format below — it's the reference sample the user approved (`resilient`, tag `sample`).

| Field | Content | Example |
|---|---|---|
| ID | `YYYYMMDD-NNNN` (see below). Never change an existing ID — the user relies on it as a permanent key. | `20260923-0001` |
| Target | The word or short phrase, as the user gave it (lowercase unless it's a proper noun). | `resilient` |
| Hint | Usually **empty**. Filled only when one word has several notes, one per sense (see below): a short English phrase that shows which sense this card asks for, without giving away the Japanese. | `roughly 100 people` |
| Meaning | Simple Japanese, one or two senses separated by `、`. Choose the most common senses; the card is for quick recall, not a dictionary entry. | `回復力のある、立ち直りが早い` |
| Audio | `[sound:<file>.mp3]` — generated, see below. | `[sound:resilient.mp3]` |
| IPA | General American IPA **without** slashes or brackets — the template already wraps it in `[...]`, so `/.../` would render as `[/.../]`. | `rɪˈzɪliənt` |
| Example | One natural English sentence with the target in `<b>…</b>`, then `<br>`, then a Japanese translation. | `Children are often more <b>resilient</b> than adults expect.<br>子どもは大人が思うより立ち直りが早いことが多い。` |
| Related | Up to three lines joined with `<br>`: `類: …`, `対: …`, `派: … (品詞)`. Omit a line when nothing good exists rather than forcing one. | `類: tough, adaptable<br>対: fragile, vulnerable<br>派: resilience (n.)` |
| Notes | `語源: …` and `英英: …` joined with `<br>`. Keep each brief. | `語源: ラテン語 resilire（跳ね返る）<br>英英: able to recover quickly after something unpleasant` |

For phrases whose parts get separated in a sentence (`take X for granted`), bold each part: `<b>take</b> clean water <b>for granted</b>`.

Tags: none by default (add only if the user asks).

## Workflow

1. **Check for duplicates.** For each word run `find_notes` with `"note:英単語-v202609" "Target:<word>"`. Anki's built-in duplicate check looks at the first field, which is ID here, so it will *not* catch repeated words — this manual check is the only guard. If a word already exists, skip it and report it at the end; don't modify the existing note.

2. **Assign IDs.** Today's date (from the environment) as `YYYYMMDD`. Find the highest existing number for today with `find_notes` query `"note:英単語-v202609" "ID:YYYYMMDD-*"` plus `include_first_field: true` (ID is the first field). Continue from max+1, or `0001` if none. Number words in the order the user listed them.

3. **Generate audio** for each word (works the same on Windows and Linux):
   ```
   uvx edge-tts --voice en-US-AriaNeural --text "<word>" --write-media <scratchpad>/audio/<file>.mp3
   ```
   File name: the word lowercased, spaces → `_`, apostrophes and other symbols dropped (`take for granted` → `take_for_granted.mp3`). Create the `audio` directory first if needed. Then store it with `store_media_file` (`filename` = file name, `path` = the mp3 path). The first run may download Python via uv; that's expected. The user chose voice `en-US-AriaNeural` — keep it unless they ask otherwise.

   If `uvx` isn't found: on Windows a fresh shell may lack it on PATH (reload PATH from the registry, or install with `winget install --id astral-sh.uv -e --scope user`); on Linux install with `curl -LsSf https://astral.sh/uv/install.sh | sh`.

4. **Add the notes** with `add_note` (or `add_notes` for several), deck `英単語`, model `英単語-v202609`, all fields filled except Hint (leave it empty unless the word is split by sense).

5. **Report** in Japanese: a compact table (ID / Target / Meaning) of what was added, plus any skipped duplicates or failures. Don't dump every field — the user will see them in Anki.

## Enriching existing notes (補完モード)

The deck also holds ~11,800 notes migrated from the old SVL12000 deck (tag `SVL12000`; see `anki/SVL-migration.md`). Most have ID, Target, Meaning, IPA and Audio but empty Example / Related / Notes. When the user asks to 補完 / fill in / enrich existing cards, fill those empty fields in batches.

1. **Pick the batch** (default 100 notes, in this priority order, sorted by ID):
   1. `"deck:英単語" tag:SVL12000 Example: tag:leech -is:suspended` (leeches still in review)
   2. `"deck:英単語" tag:SVL12000 Example: -is:suspended prop:due<=7`, then `prop:due<=30`
   3. `"deck:英単語" tag:SVL12000 Example: -is:suspended` (everything else)
2. **Read** Target, Meaning and the current Example / Related / Notes with `notes_info` (at most 100 IDs per call).
3. **Write** Example / Related / Notes in the same format as for new cards (table above). Two extra rules:
   - The example must use the sense written in Meaning, even if it's not the most common one. If Meaning looks wrong or unusual (for example `primal` = 主要な), keep Meaning and add a line to Notes such as `注意: 一般には「原始の、根源的な」の意味で使う`.
      - Many migrated notes already start Notes with the user's own memos: `混同注意: 意味→語` (words easily confused with the target) and `メモ: …` (nuance notes). These were moved out of Meaning on 2026-09-23. Keep them at the top and never rewrite them.
   - Use Notes for what makes the word hard to remember: 語法 (`rob 人 of 物`), 発音注意 (silent letters, homophones), 活用, words it's easily confused with, 注意 (other common meanings).
4. **Never overwrite.** Only fill fields that are empty. Leave Meaning, ID, IPA and Audio alone. The user's own memos in Meaning stay where they are.
5. **Update** with `update_notes` (at most 100 notes per call), then report the batch size and how many notes are left in each priority group.

Use the scripts in `scripts/` (see `scripts/README.md`) so bulk data stays out of the conversation: `status.py` for remaining counts, `fetch_batch.py <query> tmp/batch.json` to list the next batch, then write `tmp/fill.json` as `{"<note id>": ["Example", "Related", "Notes"]}` and run `fill_fields.py tmp/fill.json` (it only fills empty fields). Run them from the repo root with `uv run --no-project python scripts/<name>.py`. To release enriched leeches (「リーチを100枚解除して」), run `release_leeches.py --limit 100`.

## Splitting a word by sense (Hint)

When a word has two senses that are both worth learning (e.g. a card holds a real but less common sense and the common one is missing), the user prefers **one note per sense** over listing both in Meaning. Added 2026-12-13 for roughly, jealously, frustrate, arbitrary, breakup, shelve, protocol, let down.

- Keep the existing note (its ID and review history) for its current sense; add a new note with a new ID for the other sense. Same Target, and reuse the existing `[sound:…]` file instead of generating audio again.
- Fill **Hint on both notes** with a short English collocation or sentence that shows the sense (`treat someone roughly` / `roughly 100 people`). Don't put Japanese or the answer in Hint.
- Each note's Example must match its own sense. In Notes, point to the other card: `注意: 「おおよそ」の意味は別カード`.
- The duplicate check in step 1 will find the existing note; that's expected here.

## Words used almost only in one phrase

If a word is practically never used on its own (e.g. `behalf` → `on behalf of`), the user wants to learn **the phrase**, not the bare word. Put the phrase in Target (`on behalf of …`, with `…` for the slot), Meaning as the phrase's sense with POS `[句]`, regenerate Audio for the phrase, and note other forms in Notes (`語法: on 〜's behalf も同じ意味`). Keep the ID. First done 2026-12-13 for behalf.

## Things that don't need handling

- Audio autoplay: the user turned it off in deck options and plays audio manually on both sides, so having `{{Audio}}` on front and back is intentional. Don't suggest changing the template.
- If audio generation fails for one word (network, etc.), still add the note with Audio empty and mention it, so the rest of the batch isn't blocked.

## Settings snapshot

The note type (fields, templates, CSS) and deck preset are kept in `anki/` at the repo root. If you ever change the note type or deck options in Anki (only when the user asks), update the matching files there in the same change.
