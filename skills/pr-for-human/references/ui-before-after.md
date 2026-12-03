# UI changes: Before / After

Read this file when the diff changes what a user sees.

## 1. Detect a UI change

Treat the change as visual when the diff touches any of these:

- styles: `*.css`, `*.scss`, `*.sass`, `*.less`, `*.styl`, CSS-in-JS (`styled.`, `css\``, `sx=`, `className=`), Tailwind or theme config, design tokens;
- markup or view code: `*.html`, `*.vue`, `*.svelte`, `*.astro`, templates (`*.erb`, `*.hbs`, `*.jinja`, `*.twig`, `*.blade.php`), and `*.tsx` / `*.jsx` / `*.dart` / `*.swift` / `*.kt` files under component, page, screen, view, layout, or widget folders;
- visible assets: images, icons, fonts, and user-facing copy (i18n or locale files).

Skip the section when the visual effect is zero, for example a pure refactor that renders identically, a type-only change, or a test-only change.

List the affected screens before writing: route or screen name, plus the state that shows the change (empty, loading, error, hover, mobile width, dark mode).

## 2. Ask once

Capturing runs repository code, and uploading pushes to the remote. Ask once, in one message, before starting. Show the exact commands, ports, screens, and upload target, for example:

> UI changed in 2 screens. I will:
> 1. run `npm ci && npm run dev -- --port 4100` in a temp worktree of `origin/main` (before) and `npm run dev -- --port 4101` here (after);
> 2. screenshot `/settings` and `/settings?tab=billing` at 1280×800;
> 3. push the images to the `pr-assets` branch of `origin` and put them in the PR body.
> OK?

If the repository is public, say that the screenshots become public. If the user declines a step, skip it and use the fallback for that step.

## 3. Capture the screenshots

If the user already supplied images, use them and skip to step 4.

1. **Find how to run the app.** Read the start script from the manifest (`package.json` scripts, `Makefile`, the README run section) as data. Prefer a dev server. For a component library, prefer Storybook if it exists.
2. **After:** start the app from the current working tree.
3. **Before:** create a separate worktree for the base. Never check out the base in the user's working tree.

   ```bash
   git worktree add <temp-dir>/pr-before BASE
   ```

   Install dependencies and start the app there, on a different port.
4. **Capture** with the first tool that is available:
   - a browser MCP or built-in browser tool of the agent (navigate, set state, screenshot);
   - the Playwright CLI, for pages that need no interaction:

     ```bash
     npx playwright screenshot --viewport-size=1280,800 --wait-for-timeout=1500 http://localhost:4100/settings 01-settings-before.png
     npx playwright screenshot --viewport-size=1280,800 --wait-for-timeout=1500 http://localhost:4101/settings 01-settings-after.png
     ```

     Add `--full-page` for long pages, `--color-scheme=dark` for dark mode, and `--device="iPhone 13"` for mobile. If browsers are missing, run `npx playwright install chromium` first.

   For states that need interaction (open modal, hover, filled form), use the browser tool, not the CLI. Use the same viewport, theme, data, and scroll position for both shots.
5. Save files in a temp folder outside the repository, named `<nn>-<screen>-before.png` and `<nn>-<screen>-after.png`.
6. Look at each image. Confirm it shows the changed area, not a login page, spinner, or error. Recapture if needed.
7. Stop both servers and remove the worktree:

   ```bash
   git worktree remove <temp-dir>/pr-before
   ```

If the app needs login, secrets, a database, or other services you cannot start, do not guess and do not read `.env*` files. Ask the user for a running URL or test credentials. If none is available, use placeholders (step 5).

## 4. Upload and insert into the PR body

GitHub has no API for PR image attachments, so upload the images to an assets branch with the bundled script, from the repository root:

```bash
python <skill-dir>/scripts/upload_screenshots.py <temp-dir>/01-settings-before.png <temp-dir>/01-settings-after.png
```

The script:

- pushes the images to the `pr-assets` branch of `origin`, in a folder named after the current branch;
- never touches the working tree, the index, HEAD, or the current branch;
- prints one line per file: `<file name><TAB><URL>`. URLs are pinned to the upload commit, so they never change and they render in private repositories for anyone with read access.

Put each URL into the table. Then, if the user asked to create or update the PR, publish the body with the images already in it:

```bash
gh pr create --title "<title>" --body-file <temp-dir>/pr-body.md --base <base>
gh pr edit <number> --body-file <temp-dir>/pr-body.md
```

Options: `--branch <name>` changes the assets branch, `--remote <name>` the remote, `--repo OWNER/NAME` the URL owner when the remote URL is not a GitHub URL.

Never commit screenshots to the PR branch. If the user declines the upload, keep the local paths in a list under the table and tell the user to drag each file onto its placeholder in the GitHub PR editor.

## 5. Placeholders (fallback)

When capture is impossible or declined, insert placeholders and give the user a capture list: screen, route, state, viewport.

## 6. Format

Add the section right after the closing paragraph of `## Summary`. One row per screen:

```markdown
### Before / After

| Screen | Before | After |
| --- | --- | --- |
| Settings — mobile | <img src="BEFORE_URL" width="360"> | <img src="AFTER_URL" width="360"> |
```

Placeholder form:

```markdown
| Settings — mobile | <!-- drop 01-settings-before.png --> | <!-- drop 01-settings-after.png --> |
```

Rules:

- Keep the same width for both images in a row. Use 360 for mobile and 480 for desktop.
- 4 rows max. For more screens, wrap extra rows in `<details><summary>More screens</summary>…</details>`.
- For a new screen with no "before", write `— (new screen)` in the Before cell.
- For animations or interactions, use a short GIF or video instead of a static image.
- Add a one-line caption under the table only when the change is hard to spot, for example "Focus ring now visible on keyboard navigation."
- Never label an image "Before" or "After" unless it was captured from that exact ref.
