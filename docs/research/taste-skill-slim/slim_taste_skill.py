#!/usr/bin/env python3
"""Build the slimmed taste-skill plugin from an upstream Leonxlnx/taste-skill checkout.

Upstream keeps up to five sizes of every library photograph (1200, 1600, 1800, 2144, 2400 px)
and a 5 MB icon demo. This script keeps the 1200 px file of every photograph, rewrites the
shipped templates and manifests that pointed at a larger size, and drops files the skill
never reads at run time. The only change to a SKILL.md is a line of Traditional Chinese
trigger words at the end of its description.

Usage:
    python3 slim_taste_skill.py <upstream checkout> <output plugin dir>
"""
from __future__ import annotations

import json
import re
import shutil
import struct
import sys
from pathlib import Path

BIG_RE    : re.Pattern[str] = re.compile(r"(photos/img/m\d+)-(1600|1800|2144|2400)\.webp")
PHOTO_URL : re.Pattern[str] = re.compile(r"photos/img/m\d+-(?:1600|1800|2144|2400)\.webp")
TAG_RE    : re.Pattern[str] = re.compile(r"<(?:img|source|link)\b[^>]*>", re.I)
SRCSET_RE : re.Pattern[str] = re.compile(r'\b((?:image)?srcset)="([^"]*)"')
SRC_RE    : re.Pattern[str] = re.compile(r'\bsrc="([^"]*)"')
DIM_RE    : re.Pattern[str] = re.compile(r'\b(width|height)="(\d+)"')
BIG_SIZE  : re.Pattern[str] = re.compile(r"-(1600|1800|2144|2400)\.webp")
# Demo folders stay: references/icons.md and assets/diagrams/*.html point at assets/icons/demo/.
# Dropping them left dangling links (found in v2.6.0 slim, 2026-12-27).
DROP_DIRS : tuple[str, ...] = ()
DROP_FILES: tuple[str, ...] = ()
TRIGGERS  : dict[str, str]  = {
    "taste-skill"      : "（繁中觸發詞：設計網站、做網站、首頁設計、landing page、作品集網站、產品頁、儀表板設計、改版、重新設計、AI 味太重、看起來很制式、質感網頁。）",
    "taste-copywriting": "（繁中觸發詞：網站文案、介面文案、按鈕文字、產品描述、導覽列文字、表單文案、錯誤訊息文字、改寫成白話。）",
}


def webp_size(path: Path) -> tuple[int, int]:
    """Read the pixel size of a WebP file from its header.

    Args:
        path: Path to a ``.webp`` file.

    Returns:
        Tuple of (width, height).
    """
    head = path.read_bytes()[:40]
    kind = head[12:16]
    if kind == b"VP8 ":
        w, h = struct.unpack("<HH", head[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if kind == b"VP8L":
        bits = struct.unpack("<I", head[21:25])[0]
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    return int.from_bytes(head[24:27], "little") + 1, int.from_bytes(head[27:30], "little") + 1


def to_small(url: str) -> str:
    """Point a library photograph URL at its 1200 px file.

    Args:
        url: Text that may contain ``photos/img/m<id>-<size>.webp``.

    Returns:
        The text with every larger size replaced by 1200.
    """
    return BIG_RE.sub(r"\1-1200.webp", url)


def fix_srcset(value: str) -> str:
    """Drop the larger candidates from a srcset value.

    Args:
        value: Content of a ``srcset`` attribute.

    Returns:
        The candidates that are not a larger library size, joined again. Empty when none remain.
    """
    keep = [c.strip() for c in value.split(",") if c.strip() and not PHOTO_URL.search(c)]
    return ", ".join(keep)


def fix_tag(tag: str, dims: dict[str, tuple[int, int]]) -> str:
    """Rewrite one ``img``, ``source`` or ``link`` tag so it no longer needs a larger size.

    Args:
        tag: The whole tag text.
        dims: Real pixel size of every kept 1200 px photograph, keyed by photo id.

    Returns:
        The tag with srcset candidates dropped, src moved to 1200 and width/height rescaled.
    """
    if not PHOTO_URL.search(tag):
        return tag
    src   = SRC_RE.search(tag)
    big   = BIG_SIZE.search(src.group(1)) if src and PHOTO_URL.search(src.group(1)) else None
    tag   = SRCSET_RE.sub(lambda m: (f'{m.group(1)}="{fix_srcset(m.group(2))}"' if fix_srcset(m.group(2)) else ""), tag)
    if big:
        old   = int(big.group(1))
        attrs = {m.group(1): int(m.group(2)) for m in DIM_RE.finditer(tag)}
        pid   = re.search(r"photos/img/(m\d+)-", src.group(1)).group(1)
        if attrs.get("width") == old and "height" in attrs and pid in dims:
            tag = re.sub(r'\bheight="\d+"', f'height="{dims[pid][1]}"', tag)
            tag = re.sub(r'\bwidth="\d+"', f'width="{dims[pid][0]}"', tag)
    return to_small(tag)


def fix_html(text: str, dims: dict[str, tuple[int, int]]) -> str:
    """Rewrite a template so it only uses 1200 px library photographs.

    Args:
        text: HTML, CSS or JS text.
        dims: Real pixel size of every kept 1200 px photograph, keyed by photo id.

    Returns:
        The rewritten text. Tags are handled one by one, anything left is replaced by name.
    """
    return to_small(TAG_RE.sub(lambda m: fix_tag(m.group(0), dims), text))


def dedupe(items: list) -> list:
    """Remove repeated entries from a manifest list, keeping the first of each.

    Args:
        items: List of strings or of dicts that have a ``file`` key.

    Returns:
        The list without repeats.
    """
    seen: set[str] = set()
    out : list     = []
    for it in items:
        key = it.get("file") if isinstance(it, dict) and "file" in it else (it if isinstance(it, str) else None)
        if key is not None and key in seen:
            continue
        if key is not None:
            seen.add(key)
        out.append(it)
    return out


def fix_json(obj: object) -> object:
    """Rewrite a parsed manifest so no entry names a larger library size.

    Args:
        obj: Parsed JSON value.

    Returns:
        The rewritten value, with lists de-duplicated after the rename.
    """
    if isinstance(obj, str):
        return to_small(obj)
    if isinstance(obj, list):
        return dedupe([fix_json(x) for x in obj])
    if isinstance(obj, dict):
        return {k: fix_json(v) for k, v in obj.items()}
    return obj


def rewrite_json_file(path: Path) -> bool:
    """Rewrite one JSON file, keeping its layout when it can be reproduced.

    Args:
        path: JSON file to rewrite in place.

    Returns:
        True when the file changed.
    """
    raw = path.read_text(encoding="utf-8")
    if not PHOTO_URL.search(raw):
        return False
    data = json.loads(raw)
    for indent in (None, 1, 2, 4):
        sep = (",", ":") if indent is None else None
        if json.dumps(data, indent=indent, ensure_ascii=False, separators=sep) == raw.rstrip("\n"):
            new = json.dumps(fix_json(data), indent=indent, ensure_ascii=False, separators=sep) + ("\n" if raw.endswith("\n") else "")
            break
    else:
        new = to_small(raw)
    path.write_text(new, encoding="utf-8")
    return True


def trim_photos_json(path: Path) -> int:
    """Remove the larger files from each photograph entry of the library index.

    Args:
        path: ``assets/photos/photos.json``.

    Returns:
        Number of file entries removed.
    """
    raw    = path.read_text(encoding="utf-8")
    data   = json.loads(raw)
    removed = 0
    for p in data.get("photos", []):
        files = p.get("files")
        if isinstance(files, list):
            kept = [f for f in files if f.get("w") == 1200]
            removed += len(files) - len(kept)
            p["files"] = kept
    for indent in (None, 1, 2):
        sep = (",", ":") if indent is None else None
        if json.dumps(json.loads(raw), indent=indent, ensure_ascii=False, separators=sep) == raw.rstrip("\n"):
            path.write_text(json.dumps(data, indent=indent, ensure_ascii=False, separators=sep) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")
            return removed
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return removed


def append_triggers(skill_md: Path, text: str) -> None:
    """Append Traditional Chinese trigger words to the end of a SKILL.md description.

    Only the folded ``description: >-`` block form is handled. Nothing else in the file changes.

    Args:
        skill_md: Path to the SKILL.md file.
        text: Text to add as a last line of the description.

    Returns:
        None.
    """
    lines = skill_md.read_text(encoding="utf-8").split("\n")
    start = next(i for i, ln in enumerate(lines) if ln.startswith("description:"))
    if not lines[start].rstrip().endswith((">-", ">", "|", "|-")):
        raise ValueError(f"{skill_md}: description is not a block scalar")
    end = start + 1
    while end < len(lines) and lines[end].startswith("  "):
        end += 1
    lines.insert(end, "  " + text)
    skill_md.write_text("\n".join(lines), encoding="utf-8")


def build(src: Path, out: Path) -> dict[str, int]:
    """Create the slimmed plugin directory.

    Args:
        src: Upstream checkout root (has ``skills/`` and ``LICENSE``).
        out: Output plugin directory. Replaced if it exists.

    Returns:
        Counts of what was changed.
    """
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(src / "skills", out / "skills")
    shutil.copy(src / "LICENSE", out / "LICENSE")
    if (src / ".claude-plugin").is_dir():
        shutil.copytree(src / ".claude-plugin", out / ".claude-plugin")
    skill = out / "skills" / "taste-skill"
    stats = {"photos_removed": 0, "html_rewritten": 0, "json_rewritten": 0, "index_entries_removed": 0}
    for f in sorted((skill / "assets" / "photos" / "img").glob("*.webp")):
        if not f.name.endswith("-1200.webp"):
            f.unlink()
            stats["photos_removed"] += 1
    dims = {f.name.split("-")[0]: webp_size(f) for f in (skill / "assets" / "photos" / "img").glob("*-1200.webp")}
    for d in DROP_DIRS:
        shutil.rmtree(skill / d, ignore_errors=True)
    for f in DROP_FILES:
        (skill / f).unlink(missing_ok=True)
    for f in sorted((skill / "assets").rglob("*")):
        if f.suffix in (".html", ".css", ".js") and f.is_file():
            old = f.read_text(encoding="utf-8", errors="surrogateescape")
            new = fix_html(old, dims)
            if new != old:
                f.write_text(new, encoding="utf-8", errors="surrogateescape")
                stats["html_rewritten"] += 1
        elif f.suffix == ".json" and f.is_file() and f.name != "photos.json":
            stats["json_rewritten"] += int(rewrite_json_file(f))
    stats["index_entries_removed"] = trim_photos_json(skill / "assets" / "photos" / "photos.json")
    for name, text in TRIGGERS.items():
        if (out / "skills" / name / "SKILL.md").is_file():
            append_triggers(out / "skills" / name / "SKILL.md", text)
    return stats


def main(argv: list[str]) -> int:
    """Run the build from the command line.

    Args:
        argv: [upstream checkout, output plugin dir].

    Returns:
        Process exit code.
    """
    if len(argv) != 2:
        print(__doc__)
        return 2
    print(json.dumps(build(Path(argv[0]), Path(argv[1])), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
