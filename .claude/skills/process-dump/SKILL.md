---
name: process-dump
description: Runs automatically at the end of every dump. Use it directly only when the owner asks to process or tidy their inbox ("process dump", "process my inbox", "procesa el inbox"). Files every new dump in inbox/ into the right notes without duplicates, then pushes.
---

# process-dump: turn raw dumps into structured, deduplicated notes

`dump` captures and then always runs this skill, so the owner rarely calls it themselves. It processes **every** file in `inbox/` with `status: new`, not only the latest one. The rules live in `CLAUDE.md` (layout, note types, placement decision tree, single-home rules). This skill is the procedure. Follow every step.

## 1. Sync and orient

- `git pull --rebase` (skip if `dump` just pulled in this run).
- Read `INDEX.md`. List `inbox/`. If no file has `status: new`, reply "inbox empty" and stop.

## 2. Split into atomic pieces

Break each dump into the smallest self-contained statements. Classify each piece: action, waiting-on, open decision, decision made, person fact, idea, reference, life direction, concern, or unclear.

## 3. Route each piece (search before writing)

For each piece:

1. Translate it into clear English.
2. Find its home with the placement decision tree in `CLAUDE.md`.
3. **Search first** (`INDEX.md`, then `grep -ril` with 2-3 keywords across `areas projects people ideas resources`):
   - **Exists:** update that line in place (wording, status, date). Do not add another.
   - **Partly exists or conflicts:** update the existing note; the newer statement wins; log the change.
   - **New:** write it in its single home. Create the note from `templates/<type>.md` if needed.
4. Link instead of copying: people, projects and areas are referenced with `[[path]]`.
5. Update `next_action` and `updated` on every note touched, and add one `## Log` line saying what came in.

## 4. Close each dump

- Never edit the dump text itself. Only its frontmatter and a `## Questions` section may change.
- If everything was routed: move the file to `journal/YYYY/MM/`, set `status: processed`, and add `routed_to:` with the list of notes it fed, for example `routed_to: ["[[projects/home-renovation]]", "[[people/plumber]]"]`.
- If some pieces are unclear: leave the file in `inbox/` with a `## Questions` section (one short question per item), and route everything else.

## 5. Check, build, push

```
python3 tools/lint.py        # fix every ERROR before continuing
python3 tools/build.py
git add -A
git commit -m "dump: <one-line summary>"
git push                     # if rejected: git pull --rebase, retry; never --force
```

Nothing is filed until the push succeeds. If it fails, say so plainly.

## 6. Reply to the owner (their language, short)

- One line per note touched: what went where.
- Anything merged into existing notes.
- Questions (at most 3).
- The single most important next action now.

Do not recap the procedure.
