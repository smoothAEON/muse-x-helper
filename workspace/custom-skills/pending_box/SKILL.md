# Pending Box (optional local workflow)

This skill describes an optional local pending-items file. It does not install a hook, poll chats, or access external services.

Use it only after the operator chooses to use a pending-items workflow and confirms the canonical file path.

## File and format

- Use one canonical file, by default `~/workspace/your_files/保留箱.md`. Change this path to match the operator's workspace before use.
- Keep each section as a table with columns: 状態 ｜ 種別 ｜ 開始 ｜ スコープ ｜ 項目.
- Add one row per item. Keep the item statement concise and preserve wording when the operator asks for verbatim capture.
- Do not create duplicate copies or symlinks unless the operator explicitly configures them.

## Handling

- Record new items only when the operator asks for capture or has explicitly enabled an automatic capture convention.
- Keep progress notes brief and separate from the item statement.
- When an item is resolved, confirm whether it should be deleted or archived; do not assume deletion is desired.
- Do not create deadlines, reminders, or proactive follow-ups unless requested.
- Search archived conversations only when the operator asks for cross-conversation reconciliation and the relevant chat tools are available.

This is a reusable workflow template. Original file paths, room conventions and personal preferences should not be assumed to apply to another installation.
