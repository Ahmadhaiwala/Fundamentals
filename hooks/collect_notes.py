"""MkDocs hook: publish notes straight from the repo's own folders.

Your notes stay where they are (DataStructure/, dbms/, networking/, ...).
At build time this hook:
  * adds every Markdown note (readme.md becomes the folder's landing page),
  * turns every code file (.py, .sql, .js, ...) into a page with highlighted code,
  * copies images so notes can show them,
  * points each page's "Edit on GitHub" button at the real file.

To hide a folder from the site, add it to EXCLUDE_DIRS below.
"""

from __future__ import annotations

import os
from pathlib import Path

from mkdocs.structure.files import File, Files

REPO_ROOT = Path(__file__).resolve().parent.parent

# Folders (relative to the repo root) that never appear on the site.
EXCLUDE_DIRS = {
    ".git",
    ".github",
    ".venv",
    ".sf",
    ".sfdx",
    ".pages",
    "docs",  # already handled by MkDocs itself
    "hooks",
    "site",
    "templates",
    "node_modules",
    "__pycache__",
    "migrations",
    "infra-monitoring-lab/linux",  # practice log files, not notes
}

NOTE_EXTS = {".md"}
CODE_EXTS = {
    ".py": "python",
    ".sql": "sql",
    ".js": "javascript",
    ".ts": "typescript",
    ".java": "java",
    ".cpp": "cpp",
    ".c": "c",
    ".go": "go",
    ".sh": "bash",
}
ASSET_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".pdf"}

# Top-level files that are repo plumbing, not notes.
SKIP_ROOT_FILES = {"mkdocs.yml", "requirements.txt"}

_edit_paths: dict[str, str] = {}


def _excluded(rel_dir: str) -> bool:
    parts = rel_dir.split("/") if rel_dir else []
    for i in range(len(parts)):
        prefix = "/".join(parts[: i + 1])
        if parts[i] in EXCLUDE_DIRS or prefix in EXCLUDE_DIRS or parts[i].startswith("."):
            return True
    return False


def _code_page(rel: str, lang: str, source: str) -> str:
    name = rel.rsplit("/", 1)[-1]
    fence = "````" if "```" in source else "```"
    return f"# {name}\n\n{fence}{lang} linenums=\"1\"\n{source.rstrip()}\n{fence}\n"


def on_files(files: Files, config) -> Files:
    _edit_paths.clear()
    for dirpath, dirnames, filenames in os.walk(REPO_ROOT):
        rel_dir = Path(dirpath).relative_to(REPO_ROOT).as_posix()
        rel_dir = "" if rel_dir == "." else rel_dir
        if _excluded(rel_dir):
            dirnames[:] = []
            continue
        dirnames.sort()
        lower_names = {f.lower() for f in filenames}

        for fname in sorted(filenames):
            abs_path = Path(dirpath) / fname
            rel = f"{rel_dir}/{fname}" if rel_dir else fname
            ext = abs_path.suffix.lower()
            if not rel_dir and fname in SKIP_ROOT_FILES:
                continue
            if abs_path.stat().st_size == 0:
                continue

            if ext in NOTE_EXTS:
                src_uri = rel
                stem = abs_path.stem.lower()
                if stem == "readme" and "index.md" not in lower_names:
                    # readme.md / README.md -> the folder's landing page
                    src_uri = f"{rel_dir}/index.md" if rel_dir else "home.md"
                if files.get_file_from_path(src_uri):
                    continue
                files.append(File.generated(config, src_uri, abs_src_path=str(abs_path)))
                _edit_paths[src_uri] = rel

            elif ext in CODE_EXTS:
                src_uri = f"{rel}.md"
                text = abs_path.read_text(encoding="utf-8", errors="replace")
                files.append(File.generated(config, src_uri, content=_code_page(rel, CODE_EXTS[ext], text)))
                _edit_paths[src_uri] = rel

            elif ext in ASSET_EXTS:
                if not files.get_file_from_path(rel):
                    files.append(File.generated(config, rel, abs_src_path=str(abs_path)))

    _add_folder_indexes(files, config)
    return files


def _note_title(src_uri: str) -> str:
    """Title for a listing: front matter `title`, else first `# heading`, else filename."""
    real = _edit_paths.get(src_uri, src_uri)
    name = real.rsplit("/", 1)[-1]
    if not real.lower().endswith(".md"):
        return name  # code file: show "solution.py"
    try:
        text = (REPO_ROOT / real).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return name[:-3]
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            if line.startswith("title:"):
                return line.split(":", 1)[1].strip().strip("\"'") or name[:-3]
    for line in lines:
        if line.startswith("# "):
            return line[2:].strip()
    return name[:-3]


def _pretty(folder: str) -> str:
    return folder.replace("_", " ").replace("-", " ").strip()


def _add_folder_indexes(files: Files, config) -> None:
    """Give every folder without a readme.md a generated page listing its contents."""
    pages = [f.src_uri for f in files.documentation_pages() if f.src_uri in _edit_paths]
    folders: set[str] = set()
    for uri in pages:
        parts = uri.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            folders.add("/".join(parts[:i]))

    for folder in sorted(folders):
        index_uri = f"{folder}/index.md"
        if files.get_file_from_path(index_uri):
            continue
        depth = folder.count("/") + 1
        subfolders = sorted(
            f for f in folders if f.startswith(folder + "/") and f.count("/") == depth
        )
        notes = sorted(
            u for u in pages
            if u.rsplit("/", 1)[0] == folder and not u.endswith("/index.md")
        )
        lines = [f"# {_pretty(folder.rsplit('/', 1)[-1])}", ""]
        if subfolders:
            lines += ["## Topics", ""]
            lines += [f"- [{_pretty(s.rsplit('/', 1)[-1])}]({s.rsplit('/', 1)[-1]}/index.md)" for s in subfolders]
            lines.append("")
        if notes:
            lines += ["## Notes", ""]
            lines += [f"- [{_note_title(u)}](<{u.rsplit('/', 1)[-1]}>)" for u in notes]
            lines.append("")
        lines.append("*This page is generated. Add a `readme.md` to this folder to write your own.*")
        files.append(File.generated(config, index_uri, content="\n".join(lines) + "\n"))


def on_page_markdown(markdown, page, config, files):
    real = _edit_paths.get(page.file.src_uri)
    repo_url = (config.repo_url or "").rstrip("/")
    if real and repo_url:
        branch = config.extra.get("source_branch", "master")
        page.edit_url = f"{repo_url}/edit/{branch}/{real}"
    return markdown


def on_serve(server, config, builder):
    """Live-reload `mkdocs serve` when any note folder changes."""
    for entry in sorted(REPO_ROOT.iterdir()):
        if entry.is_dir() and not _excluded(entry.name):
            server.watch(str(entry))
    return server
