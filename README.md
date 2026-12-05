# mindvault-framework

A second brain in plain Markdown, kept structured and deduplicated by Claude. You dump thoughts in any language, from any device; Claude files them into areas, projects, people, ideas and resources, with one home per fact.

This repository is the **framework**: the rules (`CLAUDE.md`), the skills, the templates and the tools. It contains no notes. Each person keeps their notes in their own **private vault** repository, which pulls the framework from here.

## How it works

```
mindvault-framework (public)          <- rules, skills, templates, tools
   ▲ upstream        ▲ upstream
   │                 │
vault-alice (private)   vault-bob (private)   <- notes, VAULT.md
```

- A vault is a normal private repository with this one as its `upstream` remote. (Not a GitHub fork: a fork of a public repository cannot be private.)
- The framework owns the paths in `.mindvault/framework.txt`. The vault owns everything else. Neither touches the other's files, so updates never conflict.
- Before every push, `tools/upstream.py sync` copies the latest framework into the vault and commits it. The `.githooks/pre-push` hook enforces this.
- Vault-specific settings and rules live in `VAULT.md`. Vault-only skills go in `.claude/skills/my-<name>/`.

## Create a vault

1. On GitHub, create an **empty private** repository, for example `you/mindvault-you` (no README, no license).
2. Clone the framework and turn the clone into your vault:

```sh
git clone https://github.com/Perezmarc/mindvault-framework.git mindvault-you
cd mindvault-you
python3 tools/upstream.py init \
  --origin https://github.com/you/mindvault-you.git \
  --owner "Your name" --language Spanish --timezone Europe/Madrid
git push -u origin main
```

`init` renames the clone's `origin` to `upstream`, points `origin` at your vault, enables the pre-push hook, and writes `VAULT.md` and a starter `areas/life-roadmap.md`.

3. Open the vault with Claude Code (or a Claude project with the vault repository attached) and say "dump: ...".

## Skills

Skills run only when you ask for the vault explicitly: you invoke the skill, or you say you are dictating to or asking about your vault ("te lo dicto", "mi vault", "mi mind vault"). Ordinary conversation is never saved. When it is unclear, Claude asks once whether to save it.

| Skill | What it does | Say, for example | Writes |
|---|---|---|---|
| `dump` | Saves your text verbatim to `inbox/` and pushes it, so nothing is lost, then always runs `process-dump`. | "dump: ...", "te lo dicto: ...", "apúntalo en mi vault" | `inbox/` |
| `process-dump` | Files every waiting dump into the right notes: splits it into pieces, translates to English, finds each piece's single home (project, area, person, idea, resource), creates or extends notes without duplicates, links initiatives, and moves the dump to `journal/`. Unclear pieces stay in `inbox/` with questions. Runs after every `dump`; you rarely call it. | "procesa el inbox del vault" | knowledge notes, `journal/` |
| `today` | Picks at most 3 priorities for today from open tasks, due dates, blockers and worries. | "qué hago hoy según mi vault" | `views/today.md` |
| `inbox` | Ranks every open task in tiers (now, next, later, waiting) and flags what needs attention. | "inbox del vault", "my vault tasks" | `views/inbox.md` |
| `review` | Weekly review: processes leftovers, ticks and archives finished work, merges duplicates, surfaces stale notes and old ideas, sets the week's 3 outcomes. | "weekly review", "revisa el vault" | notes, `archive/`, `views/week.md` |
| `roadmap` | Big picture: overall direction (`areas/life-roadmap`) and a direction per area, with what is active, what drifts and what is missing. Records direction you state. | "roadmap del vault", "hacia dónde vamos según mi vault" | `views/roadmap.md`, area notes |
| `iterate` | Goes deeper on one project, idea, area or decision. First agrees the goal (launch it, unblock next steps, clean up assumed solutions, or your own), then asks up to 3 sharp questions per round and writes the answers into the note. | "iterate the home renovation", "vamos a definir X en el vault" | that note, `journal/` |
| `mindmap` | Interactive mind map from areas down to single tasks. `python3 tools/mindmap.py --serve` makes it editable: each save is linted, built, committed and pushed. `--export <note>` writes one branch as a self-contained HTML page to share, published as a Claude artifact when possible. | "mindmap", "visualize my vault" | `views/mindmap.html` |

The full procedures are in `.claude/skills/<name>/SKILL.md`; the rules they follow are in `CLAUDE.md`.

## Plugin alternative

The same skills also ship as a Claude Code plugin: [mindvault-plugin](https://github.com/Perezmarc/mindvault-plugin). With the plugin, the skills and rules come from the plugin instead of being copied into each vault, so a vault can hold only notes.

```
/plugin marketplace add Perezmarc/mindvault-plugin
/plugin install mindvault@mindvault
```

Use one approach per vault: this framework (`upstream` sync) or the plugin.

## Tools

- `python3 tools/lint.py`: check the vault against the schema.
- `python3 tools/build.py`: regenerate `INDEX.md` and `views/` (including `views/mindmap.html`, an interactive mind map).
- `python3 tools/mindmap.py --serve`: open the mind map with editing; each save is linted, built, committed and pushed.
- `python3 tools/mindmap.py --export projects/x --out share.html`: one branch as a self-contained HTML page to share.
- `python3 tools/upstream.py sync | check | init | framework-check`: keep a vault in sync with this framework.

Open a vault folder in Obsidian to browse it.

## Changing the framework

Make the change here, never inside a vault. Update `CLAUDE.md`, `templates/` and `tools/lint.py` together, and add a line to the changelog in `CLAUDE.md`. Every vault picks the change up on its next push.

## License

[MIT](LICENSE).
