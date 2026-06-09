# Comments and Tracked Changes

Tracked changes and comments are fragile because they cross document content, metadata, and relationship files. Prefer minimal edits and verify in Word-compatible rendering.

## Tracked Changes

- Mark only the changed words or runs, not unrelated surrounding text.
- Use insertions for new text and deletions for removed text.
- Preserve existing run properties so formatting remains stable.
- When deleting an entire paragraph, mark the paragraph content and paragraph mark so accepting changes does not leave an empty paragraph.
- Use a consistent author name requested by the user; otherwise use the current agent or organization convention.

## Comments

- Comments require `word/comments.xml` and references from the document body.
- Comment range markers belong beside runs as paragraph children, not inside text runs.
- Replies may require extended comment metadata depending on the target editor.
- Keep comment ids unique.

## Review QA

Validate the package, then open or render it in a tool that displays comments and tracked changes. If the recipient will use Microsoft Word, Word is the final compatibility target.
