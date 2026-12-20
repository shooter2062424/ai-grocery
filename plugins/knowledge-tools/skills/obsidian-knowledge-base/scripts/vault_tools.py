#!/usr/bin/env python3
"""Lint, query and refactor a folder of Obsidian-style markdown notes.

Works on any folder of ``.md`` files. Obsidian does not need to be installed.
It follows Obsidian's link rules: wikilinks resolve by file name, ignoring case.

Commands:
    lint       Report broken links, orphans, dead ends, duplicates and frontmatter errors.
    backlinks  List the notes that link to one note.
    rename     Rename a note and rewrite every link to it. Dry run unless --apply.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS : frozenset[str]   = frozenset({".obsidian", ".git", ".trash", "node_modules"})
FENCE_RE  : re.Pattern[str]  = re.compile(r"^\s*(```|~~~)")
INLINE_RE : re.Pattern[str]  = re.compile(r"`[^`\n]*`")
LINK_RE   : re.Pattern[str]  = re.compile(r"(!?)\[\[([^\[\]|#^]*)((?:#[^\[\]|]*)?)((?:\|[^\[\]]*)?)\]\]")
BAD_CHARS : re.Pattern[str]  = re.compile(r'[\\/:*?"<>|#^\[\]]')


@dataclass
class Link:
    """One wikilink found in a note."""

    target  : str
    embed   : bool
    start   : int
    end     : int
    in_front: bool


@dataclass
class Note:
    """One markdown note and what was parsed out of it."""

    path     : Path
    name     : str
    text     : str
    front    : dict[str, list[str]] = field(default_factory=dict)
    front_end: int                  = 0
    unquoted : list[str]            = field(default_factory=list)
    links    : list[Link]           = field(default_factory=list)
    has_front: bool                 = False


def mask_code(text: str) -> str:
    """Blank out fenced code blocks and inline code, keeping every offset unchanged.

    Args:
        text: Raw note text.

    Returns:
        Text of the same length where code characters are replaced by spaces.
    """
    out: list[str] = []
    in_fence       = False
    for line in text.splitlines(keepends=True):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            out.append(re.sub(r"[^\n]", " ", line))
        elif in_fence:
            out.append(re.sub(r"[^\n]", " ", line))
        else:
            out.append(INLINE_RE.sub(lambda m: " " * len(m.group(0)), line))
    return "".join(out)


def parse_front(text: str) -> tuple[dict[str, list[str]], int, list[str], bool]:
    """Parse a small YAML subset from the frontmatter block at the top of a note.

    Args:
        text: Raw note text.

    Returns:
        Tuple of (properties as lists of strings, offset where the body starts,
        keys whose wikilink value is not quoted, whether a frontmatter block exists).
    """
    if not text.startswith("---"):
        return {}, 0, [], False
    lines  = text.splitlines(keepends=True)
    end    = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), None)
    if end is None:
        return {}, 0, [], False
    props   : dict[str, list[str]] = {}
    unquoted: list[str]            = []
    key     : str | None           = None
    for line in lines[1:end]:
        item = re.match(r"^\s+-\s*(.*)$", line.rstrip())
        pair = re.match(r"^([A-Za-z0-9_\-]+):\s*(.*)$", line.rstrip())
        if pair:
            key, val = pair.group(1), pair.group(2).strip()
            props[key] = []
            if val.startswith("[[") and not val.startswith('"'):
                unquoted.append(key)
            elif val.startswith("[") and val.endswith("]"):
                props[key] = [v.strip().strip("\"'") for v in val[1:-1].split(",") if v.strip()]
            elif val:
                props[key] = [val.strip("\"'")]
        elif item and key is not None:
            val = item.group(1).strip()
            if val.startswith("[["):
                unquoted.append(key)
            props[key].append(val.strip("\"'"))
    return props, sum(len(x) for x in lines[: end + 1]), unquoted, True


def load_note(path: Path) -> Note:
    """Read one note from disk and extract its frontmatter and wikilinks.

    Args:
        path: Path to a ``.md`` file.

    Returns:
        The parsed note.
    """
    text                                = path.read_text(encoding="utf-8", errors="replace")
    front, front_end, unquoted, has     = parse_front(text)
    note                                = Note(path=path, name=path.stem, text=text, front=front, front_end=front_end, unquoted=unquoted, has_front=has)
    masked                              = mask_code(text)
    for m in LINK_RE.finditer(masked):
        note.links.append(Link(target=m.group(2).strip(), embed=bool(m.group(1)), start=m.start(), end=m.end(), in_front=m.start() < front_end))
    return note


def load_vault(root: Path) -> list[Note]:
    """Load every markdown note under a folder, skipping hidden tool folders.

    Args:
        root: Vault root folder.

    Returns:
        Notes sorted by path.
    """
    notes: list[Note] = []
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        notes.append(load_note(path))
    return notes


class Index:
    """Resolve wikilink targets the way Obsidian does: by file name, ignoring case."""

    def __init__(self, root: Path, notes: list[Note]) -> None:
        """Build lookup tables for notes and attachments.

        Args:
            root: Vault root folder.
            notes: All loaded notes.

        Returns:
            None.
        """
        self.root                              = root
        self.by_name: dict[str, list[Note]]    = defaultdict(list)
        self.by_path: dict[str, Note]          = {}
        self.files  : set[str]                 = set()
        for n in notes:
            self.by_name[n.name.lower()].append(n)
            self.by_path[n.path.relative_to(root).with_suffix("").as_posix().lower()] = n
        for p in root.rglob("*"):
            if p.is_file() and not any(part in SKIP_DIRS for part in p.relative_to(root).parts):
                self.files.add(p.name.lower())

    def resolve(self, target: str) -> Note | None:
        """Find the note a wikilink target points to.

        Args:
            target: Link target without heading or alias, for example ``Folder/Note``.

        Returns:
            The note, or None when the target is empty, an attachment, or unresolved.
        """
        t = target.strip().lower()
        if t.endswith(".md"):
            t = t[:-3]
        if not t:
            return None
        if "/" in t:
            hit = self.by_path.get(t.strip("/"))
            if hit:
                return hit
            return next((n for p, n in self.by_path.items() if p.endswith("/" + t.strip("/"))), None)
        hits = self.by_name.get(t, [])
        return hits[0] if hits else None

    def is_attachment(self, target: str) -> bool:
        """Tell whether a target names an existing non-note file such as an image.

        Args:
            target: Link target as written.

        Returns:
            True when a file with that name exists in the vault.
        """
        return Path(target).name.lower() in self.files


def is_moc(note: Note) -> bool:
    """Tell whether a note is a map of content, marked by ``type: moc``.

    Args:
        note: A parsed note.

    Returns:
        True when the frontmatter ``type`` is ``moc``.
    """
    return (note.front.get("type") or [""])[0] == "moc"


def rel_path(root: Path, note: Note) -> str:
    """Give a note's path relative to the vault root.

    Args:
        root: Vault root folder.
        note: A parsed note.

    Returns:
        Posix-style relative path as text.
    """
    return note.path.relative_to(root).as_posix()


def prop_targets(note: Note, key: str, index: Index) -> list[Note]:
    """Resolve the wikilinks written in one frontmatter property.

    Args:
        note: Note whose frontmatter is read.
        key: Property name, for example ``contradicts``.
        index: Link index of the vault.

    Returns:
        Notes the property points to. Unresolved links are skipped.
    """
    hits: list[Note] = []
    for val in note.front.get(key, []):
        for m in LINK_RE.finditer(val):
            hit = index.resolve(m.group(2))
            if hit is not None:
                hits.append(hit)
    return hits


def lint(root: Path, need: list[str]) -> dict[str, object]:
    """Check a vault and collect problems.

    Args:
        root: Vault root folder.
        need: Frontmatter keys every note must have.

    Returns:
        Report dict. Keys under ``errors`` should be fixed, keys under ``warnings`` reviewed.
    """
    notes   = load_vault(root)
    index   = Index(root, notes)
    inbound : dict[Path, set[Path]]     = defaultdict(set)
    outbound: dict[Path, int]           = defaultdict(int)
    wanted  : dict[str, list[str]]      = defaultdict(list)
    for n in notes:
        for lk in n.links:
            if lk.embed and index.is_attachment(lk.target):
                continue
            hit = index.resolve(lk.target)
            if hit is None:
                if lk.target and not index.is_attachment(lk.target):
                    wanted[lk.target].append(n.name)
                continue
            if hit.path != n.path:
                inbound[hit.path].add(n.path)
                outbound[n.path] += 1
    moc_linked = {p for n in notes if is_moc(n) for lk in n.links for p in [getattr(index.resolve(lk.target), "path", None)] if p}
    dup        = {name: [rel_path(root, n) for n in ns] for name, ns in index.by_name.items() if len(ns) > 1}
    missing    = {rel_path(root, n): [k for k in need if k not in n.front] for n in notes if any(k not in n.front for k in need)}
    unquoted   = {rel_path(root, n): n.unquoted for n in notes if n.unquoted}
    bad_names  = [n.name for n in notes if BAD_CHARS.search(n.name)]
    orphans    = [rel_path(root, n) for n in notes if not inbound[n.path] and not is_moc(n)]
    dead_ends  = [rel_path(root, n) for n in notes if outbound[n.path] == 0]
    not_in_moc = [rel_path(root, n) for n in notes if n.path not in moc_linked and not is_moc(n)]
    one_sided  = sorted({f"{rel_path(root, n)} -> {rel_path(root, t)}" for n in notes for t in prop_targets(n, "contradicts", index) if n not in prop_targets(t, "contradicts", index)})
    replaced   = {t.path for n in notes for t in prop_targets(n, "supersedes", index)}
    no_newer   = [rel_path(root, n) for n in notes if (n.front.get("status") or [""])[0] == "superseded" and n.path not in replaced]
    return {
        "notes": len(notes),
        "errors": {"duplicate_names": dup, "unquoted_wikilink_in_frontmatter": unquoted, "bad_characters_in_name": bad_names, "missing_frontmatter": missing},
        "warnings": {"unresolved_links": {k: sorted(set(v)) for k, v in sorted(wanted.items())}, "orphans": orphans, "dead_ends": dead_ends, "not_linked_from_any_moc": not_in_moc, "contradicts_not_reciprocal": one_sided, "superseded_without_replacement": no_newer},
    }


def print_report(rep: dict[str, object]) -> int:
    """Print a lint report for people and return a process exit code.

    Args:
        rep: Report from :func:`lint`.

    Returns:
        1 when there is at least one error, else 0.
    """
    errors   = rep["errors"]
    warnings = rep["warnings"]
    print(f"notes: {rep['notes']}")
    for title, block in (("ERRORS", errors), ("WARNINGS", warnings)):
        print(f"\n== {title} ==")
        for key, val in block.items():
            size = len(val)
            print(f"- {key}: {size}")
            if isinstance(val, dict):
                for k, v in list(val.items())[:15]:
                    print(f"    {k}  <- {v}")
            else:
                for v in val[:15]:
                    print(f"    {v}")
            if size > 15:
                print(f"    ... {size - 15} more")
    return 1 if any(errors.values()) else 0


def cmd_backlinks(root: Path, name: str) -> int:
    """Print every note that links to a given note.

    Args:
        root: Vault root folder.
        name: Note name, with or without path.

    Returns:
        0 on success, 2 when the note does not exist.
    """
    notes  = load_vault(root)
    index  = Index(root, notes)
    target = index.resolve(name)
    if target is None:
        print(f"no such note: {name}", file=sys.stderr)
        return 2
    for n in notes:
        hits = [lk for lk in n.links if index.resolve(lk.target) is target and n.path != target.path]
        if hits:
            print(f"{n.path.relative_to(root)}  ({len(hits)})")
    return 0


def cmd_rename(root: Path, old: str, new: str, apply: bool, plain: bool) -> int:
    """Rename a note and rewrite every link that points to it.

    A bare ``[[Old]]`` becomes ``[[New|Old]]`` so the visible text stays the same,
    as Obsidian does. Use ``plain`` to write ``[[New]]`` instead.

    Args:
        root: Vault root folder.
        old: Current note name.
        new: New note name, without ``.md``.
        apply: Write changes. When False only print what would change.
        plain: Rewrite bare links to ``[[New]]`` without keeping the old text.

    Returns:
        0 on success, 2 on a bad argument.
    """
    if BAD_CHARS.search(new):
        print(f"new name has characters that break wikilinks: {new}", file=sys.stderr)
        return 2
    notes  = load_vault(root)
    index  = Index(root, notes)
    target = index.resolve(old)
    if target is None:
        print(f"no such note: {old}", file=sys.stderr)
        return 2
    if index.resolve(new) is not None:
        print(f"a note named {new} already exists", file=sys.stderr)
        return 2
    changed = 0
    for n in notes:
        edits = [lk for lk in n.links if index.resolve(lk.target) is target]
        if not edits:
            continue
        text = n.text
        for lk in sorted(edits, key=lambda x: -x.start):
            m     = LINK_RE.match(text, lk.start)
            bang  = m.group(1)
            rest  = m.group(3)
            alias = m.group(4)
            if not alias and not plain and not lk.embed:
                alias = "|" + m.group(2).strip()
            prefix = m.group(2)[: len(m.group(2)) - len(m.group(2).lstrip())]
            newtgt = re.sub(re.escape(Path(m.group(2).strip()).name.removesuffix(".md")) + r"$", new, m.group(2).strip(), flags=re.I)
            text   = text[: lk.start] + f"{bang}[[{prefix}{newtgt}{rest}{alias}]]" + text[lk.end :]
        changed += len(edits)
        print(f"{'rewrite' if apply else 'would rewrite'} {len(edits)} link(s) in {n.path.relative_to(root)}")
        if apply:
            n.path.write_text(text, encoding="utf-8")
    dest = target.path.with_name(new + ".md")
    print(f"{'rename' if apply else 'would rename'} {target.path.relative_to(root)} -> {dest.name}  ({changed} links)")
    if apply:
        target.path.rename(dest)
    return 0


def main(argv: list[str]) -> int:
    """Parse command-line arguments and run one command.

    Args:
        argv: Arguments after the program name.

    Returns:
        Process exit code.
    """
    ap  = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1  = sub.add_parser("lint")
    p1.add_argument("root", type=Path)
    p1.add_argument("--require", default="type", help="comma separated frontmatter keys every note needs (default: type)")
    p1.add_argument("--json", action="store_true")
    p2  = sub.add_parser("backlinks")
    p2.add_argument("root", type=Path)
    p2.add_argument("name")
    p3  = sub.add_parser("rename")
    p3.add_argument("root", type=Path)
    p3.add_argument("old")
    p3.add_argument("new")
    p3.add_argument("--apply", action="store_true")
    p3.add_argument("--plain", action="store_true", help="write [[New]] instead of [[New|Old]]")
    a   = ap.parse_args(argv)
    if a.cmd == "lint":
        rep = lint(a.root, [k for k in a.require.split(",") if k])
        if a.json:
            print(json.dumps(rep, ensure_ascii=False, indent=1))
            return 1 if any(rep["errors"].values()) else 0
        return print_report(rep)
    if a.cmd == "backlinks":
        return cmd_backlinks(a.root, a.name)
    return cmd_rename(a.root, a.old, a.new, a.apply, a.plain)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
