# How to add notes

Notes live in the repo's normal folders (`DataStructure/`, `dbms/`, `networking/`, ...).
Every push to `master` rebuilds this site, and new notes show up in the sidebar and in search automatically.

## Option 1: in the browser (Pages CMS)

1. Open [app.pagescms.org](https://app.pagescms.org) and sign in with GitHub.
2. Pick the **Fundamentals** repo.
3. Choose a topic (e.g. *Data Structures & Algorithms*) and open the folder you want, e.g. `sliding_window`.
4. Click **New entry**, fill in the title, tags, difficulty and link, and write the note. The editor starts with the note template.
5. **Save**. That's a commit; the site updates about a minute later.

To **edit** a note, open it and save. To **delete** one, use its menu → *Delete*.

## Option 2: from the site

Every page has an **Edit** (pencil) button that opens the file on GitHub.

## Option 3: on your laptop

Copy a template from `templates/` (`problem.md` for LeetCode-style problems, `concept.md` for theory), put it in the right folder, write it, then commit and push.

Preview locally with live reload:

```powershell
.venv\Scripts\mkdocs serve
```

## Rules that keep the site tidy

- **One note = one `.md` file.** A folder's `readme.md` becomes that folder's landing page.
- **Code files** (`.py`, `.sql`, `.js`, ...) get their own page automatically. To show code *inside* a note, paste it in a fenced block, or embed the file:

    ````markdown
    ```python
    ;--8<-- "DataStructure/dfs/3568.minimum_moves_to_clean_classroom.py"
    ```
    ````

- **Front matter is optional** but gives you tags and a nicer title:

    ```yaml
    ---
    title: "142. Linked List Cycle II"
    tags: [linked-list, floyd]
    difficulty: medium
    link: https://leetcode.com/problems/linked-list-cycle-ii/
    ---
    ```

- **Pasting from ChatGPT:** check that code blocks still have their line breaks. Paste with *Ctrl+Shift+V* (plain text) if they collapse into one line.
- Use `snake_case` folder names without spaces.
- Callouts: `!!! tip`, `!!! warning`, `!!! note`, followed by indented text.
