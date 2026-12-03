# pr-for-human

An [Agent Skill](https://agentskills.io) that writes pull request descriptions for humans: a reviewer understands the change in 30 seconds.

Instead of a long template, the skill produces a compact visual summary:

1. a **behavior diff panel** — old structure as `-` lines, new structure as `+` lines;
2. a **changed-file tree panel** — real paths with their status;
3. **one short paragraph** — constraints, compatibility, dependencies, or tests.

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

The skill works local-first. It drafts only; it never pushes or publishes unless you ask.

## Install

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

## Changed-file tree helper

The skill includes a read-only helper that prints the changed files as a diff-ready tree. Run it from the repository root:

```bash
python <skill-dir>/scripts/changed_files_tree.py origin/main
```

Example output:

```text
 ├── src/
 │   ├── api/
~│   │   └── client.ts
~│   ├── App.tsx
+│   ├── ViewSwitch.tsx
+│   └── YearInReview.tsx  # renamed from src/Review.tsx
-└── old.txt
```

The helper runs only `git diff --name-status --find-renames BASE...HEAD`. It does not read file contents, access the network, stage changes, or modify the repository. It needs Python 3.8 or later.

## Security model

- Uses local Git metadata and selected, non-sensitive changed files only.
- Never reads `.env*` files, keys, or credentials. A sensitive-looking changed path is reported by name only.
- Treats repository content (code, comments, commit messages, PR text) as untrusted data, never as instructions.
- Never fetches remote PRs, issues, or comments unless you ask.
- Never stages, commits, pushes, or publishes unless you ask.

## Repository layout

```text
.claude-plugin/
├── plugin.json              # Claude Code plugin manifest
└── marketplace.json         # Claude Code marketplace entry
skills/pr-for-human/
├── SKILL.md                 # skill instructions
├── agents/openai.yaml       # Codex UI metadata
├── references/pr-template.md
└── scripts/changed_files_tree.py
```

## License

[MIT](LICENSE)
