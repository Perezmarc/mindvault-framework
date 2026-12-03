---
name: dump
description: Use when the owner dumps thoughts, tasks, ideas, problems, worries or decisions, in any language ("dump", "mind dump", "note this", "apunta esto"). Saves their text verbatim to inbox/, pushes, then always runs process-dump to file it into the right notes.
---

# dump: capture first, then always process

`dump` has two parts and always runs both: capture the raw text safely, then hand over to `process-dump`, which structures it. Capture comes first and is pushed on its own, so a thought is never lost if processing fails. The rules for the raw layer live in `CLAUDE.md` ("Layers", "File naming"). Follow every step.

1. `git pull --rebase`. If the repo is not cloned in this session yet, attach the vault repository (see `VAULT.md`) and clone it first.
2. Take the owner's text exactly as they wrote it: same language, wording, typos and line breaks. Strip only the trigger word itself ("dump:", "apunta esto:"). If the message holds several unrelated thoughts, keep them in one file; `process-dump` splits them.
3. Write `inbox/YYYY-MM-DD-HHMM.md` (owner's time zone from `VAULT.md`; add `-2`, `-3` if the name exists) from `templates/dump.md`:

```markdown
---
type: dump
captured: YYYY-MM-DDTHH:MM
status: new
---
<the owner's text, verbatim>
```

4. Do not translate, summarise or touch any other file in this step. Never edit an existing dump's text.
5. `python3 tools/lint.py` (fix every ERROR in the new file), then `python3 tools/build.py`.
6. `git add -A && git commit -m "dump: capture <3-6 word gist in English>" && git push`. If rejected: `git pull --rebase`, retry; never `--force`. If the push fails, tell the owner plainly and stop.
7. **Always** run the `process-dump` procedure (`.claude/skills/process-dump/SKILL.md`) right away. It files this dump and any other `status: new` file left in `inbox/`. Do not ask the owner first.
8. Reply once, at the end, with `process-dump`'s reply. Do not send a separate "captured" message unless processing fails; then say the dump is safe in `inbox/` and what failed.
