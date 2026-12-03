# UI changes: Before / After

Read this file when the diff changes what a user sees.

## 1. Detect a UI change

Treat the change as visual when the diff touches any of these:

- styles: `*.css`, `*.scss`, `*.sass`, `*.less`, `*.styl`, CSS-in-JS (`styled.`, `css\``, `sx=`, `className=`), Tailwind or theme config, design tokens;
- markup or view code: `*.html`, `*.vue`, `*.svelte`, `*.astro`, templates (`*.erb`, `*.hbs`, `*.jinja`, `*.twig`, `*.blade.php`), and `*.tsx` / `*.jsx` / `*.dart` / `*.swift` / `*.kt` files under component, page, screen, view, layout, or widget folders;
- visible assets: images, icons, fonts, and user-facing copy (i18n or locale files).

Skip the section when the visual effect is zero, for example a pure refactor that renders identically, a type-only change, or a test-only change.

List the affected screens before writing: route or screen name, plus the state that shows the change (empty, loading, error, hover, mobile width, dark mode).

## 2. Get the screenshots

Use the first source that applies.

### A. The user supplies images

Use them. Do not capture new ones.

### B. Capture them (only with explicit user authorization)

Running the app executes repository code, so ask first. State the exact commands you will run.

1. **After:** run the app from the current working tree.
2. **Before:** create a separate worktree for the base. Never check out the base in the user's working tree.

   ```bash
   git worktree add <temp-dir>/pr-before BASE
   ```

   Install dependencies and run the app there, on a different port.
3. Capture each listed screen with an available browser tool (for example Playwright or a browser MCP). Use the same viewport, theme, data, and scroll position for both shots.
4. Save files outside the repository, named `<nn>-<screen>-before.png` and `<nn>-<screen>-after.png`.
5. Stop both servers and remove the worktree:

   ```bash
   git worktree remove <temp-dir>/pr-before
   ```

Never commit screenshots to the repository unless the user asks.

### C. No images available

Insert placeholders and give the user a capture list: screen, route, state, viewport.

## 3. Put images in the PR

GitHub hosts PR images only when they are uploaded through the web editor. `gh` cannot upload them.

- Tell the user to drag each file onto its placeholder in the PR editor. GitHub replaces it with a `https://github.com/user-attachments/...` URL.
- If an image URL already exists, use it directly.

## 4. Format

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
