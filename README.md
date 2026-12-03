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

`dump` (capture, then `process-dump` files it), `process-dump`, `today`, `inbox`, `review`, `roadmap`, `iterate`, `diagram`. See `CLAUDE.md` ("Skills").

## Tools

- `python3 tools/lint.py`: check the vault against the schema.
- `python3 tools/build.py`: regenerate `INDEX.md` and `views/` (including `views/diagram.html`, an interactive mind map).
- `python3 tools/diagram.py --serve`: open the mind map with editing; each save is linted, built, committed and pushed.
- `python3 tools/upstream.py sync | check | init | framework-check`: keep a vault in sync with this framework.

Open a vault folder in Obsidian to browse it.

## Changing the framework

Make the change here, never inside a vault. Update `CLAUDE.md`, `templates/` and `tools/lint.py` together, and add a line to the changelog in `CLAUDE.md`. Every vault picks the change up on its next push.
