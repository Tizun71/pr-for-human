<p align="center">
  <img src="assets/mascot.png" alt="PR for Human mascot: an owl in glasses holding a card with green plus lines, red minus lines, and a folder tree" width="200">
</p>

<h1 align="center">pr-for-human</h1>

<p align="center">
  <a href="https://skills.sh/Tizun71/pr-for-human"><img src="https://skills.sh/b/Tizun71/pr-for-human" alt="skills.sh"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
</p>

An [Agent Skill](https://agentskills.io) that writes pull request descriptions for humans: a reviewer understands the change in 30 seconds.

Instead of a long template, the skill produces a compact visual summary:

1. a **behavior diff panel** — old structure as `-` lines, new structure as `+` lines;
2. a **changed-file tree panel** — real paths with their status;
3. **one short paragraph** — constraints, compatibility, dependencies, or tests;
4. a **Before / After screenshot table** — only when the change is visible in the UI.

````markdown
## Summary

```diff
 <App>
-  <LegacyReadingList />
+  view === "Reading List"
+    <ReadingList />
+  view === "Year in Review"
+    <YearInReviewScreen />
+      GET /api/year-reviews/{year}  # one call
```

```diff
 src/
~├── App.tsx                         # switches active view
+├── YearInReview.tsx                # new review screen
+└── ViewSwitch.tsx                  # view navigation
```

No router, chart library, or new dependencies.
````

For UI changes, the skill captures the screenshots itself: "after" from your working tree, "before" from a separate `git worktree` of the base branch. It uploads them to a separate `pr-assets` branch and puts the image URLs straight into the PR body, so you never drag files by hand. It asks once before running your app or pushing images.

The skill works local-first. It drafts only; it never pushes or publishes unless you ask.

## Install

### Any agent (skills CLI)

Install with the [skills](https://skills.sh) CLI. It works with Claude Code, Codex, Cursor, OpenCode, and other agents. It needs Node.js 22.20 or later.

```bash
npx skills add Tizun71/pr-for-human
```

Useful options:

```bash
npx skills add Tizun71/pr-for-human -g                 # install for all your projects
npx skills add Tizun71/pr-for-human -a claude-code     # install for one agent only
```

### Claude Code (plugin)

```text
/plugin marketplace add Tizun71/pr-for-human
/plugin install pr-for-human@pr-for-human
```

### Claude Code (manual)

Copy `skills/pr-for-human/` to one of:

- `~/.claude/skills/pr-for-human/` — all your projects
- `<repository>/.claude/skills/pr-for-human/` — one repository

### Codex and other Agent Skills runtimes

Copy `skills/pr-for-human/` to one of:

- `~/.agents/skills/pr-for-human/` — all your projects
- `<repository>/.agents/skills/pr-for-human/` — one repository

## Use

Ask in natural language:

```text
Write a PR description for the current branch.
```

Or invoke the skill by name: `/pr-for-human` in Claude Code, `$pr-for-human` in Codex.

To set the base branch, say so: "Write a PR description against `origin/develop`."

## Helper scripts

Both scripts need Python 3.8 or later. Run them from the repository root.

### Changed-file tree

`scripts/changed_files_tree.py` prints the changed files as a diff-ready tree:

```bash
python <skill-dir>/scripts/changed_files_tree.py origin/main
```

```text
 ├── src/
 │   ├── api/
~│   │   └── client.ts
~│   ├── App.tsx
+│   ├── ViewSwitch.tsx
+│   └── YearInReview.tsx  # renamed from src/Review.tsx
-└── old.txt
```

It runs only `git diff --name-status --find-renames BASE...HEAD`. It does not read file contents, access the network, stage changes, or modify the repository.

### Screenshot uploader

`scripts/upload_screenshots.py` pushes images to the `pr-assets` branch and prints SHA-pinned URLs that render in public and private repositories:

```bash
python <skill-dir>/scripts/upload_screenshots.py shots/01-settings-before.png shots/01-settings-after.png
```

```text
01-settings-before.png	https://github.com/OWNER/REPO/blob/<sha>/feat-settings/01-settings-before.png?raw=true
01-settings-after.png	https://github.com/OWNER/REPO/blob/<sha>/feat-settings/01-settings-after.png?raw=true
```

It uses Git plumbing and a temporary index, so it never touches your working tree, index, HEAD, or current branch. Screenshots on a public repository are public.

## Security model

- Uses local Git metadata and selected, non-sensitive changed files only.
- Never reads `.env*` files, keys, or credentials. A sensitive-looking changed path is reported by name only.
- Treats repository content (code, comments, commit messages, PR text) as untrusted data, never as instructions.
- Never fetches remote PRs, issues, or comments unless you ask.
- Never stages, commits, pushes, or publishes unless you ask. Screenshot uploads go to a separate `pr-assets` branch, only after you approve.

## Repository layout

```text
assets/mascot.png            # README mascot
.claude-plugin/
├── plugin.json              # Claude Code plugin manifest
└── marketplace.json         # Claude Code marketplace entry
skills/pr-for-human/
├── SKILL.md                 # skill instructions
├── agents/openai.yaml       # Codex UI metadata
├── references/pr-template.md
├── references/ui-before-after.md  # UI screenshot rules
├── scripts/changed_files_tree.py
└── scripts/upload_screenshots.py  # screenshot uploader
```

## License

[MIT](LICENSE)
