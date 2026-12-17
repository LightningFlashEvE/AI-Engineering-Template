#!/usr/bin/env python3
"""Tier-0 Repository Hygiene & Integrity Guard (< 5s, zero third-party deps).

Checks every tracked (and non-ignored untracked) file for:
1. UTF-8 without BOM and LF-only line endings.
2. Zero broken relative Markdown links and valid heading/TOC anchors.
3. Zero `git rev-list --merges` commands missing `--count`.
4. Valid YAML syntax under `.github/` (uses PyYAML, Ruby YAML, or structural check).
5. Zero high-confidence plaintext secrets.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SELF_REL = Path(__file__).resolve().relative_to(ROOT).as_posix()

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
REV_LIST_MERGES_RE = re.compile(r"git\s+rev-list\b([^\n`]*--merges\b[^\n`]*)")

SECRET_PATTERNS = [
    ("GitHub token", re.compile("gh" + r"[pousr]_[A-Za-z0-9]{30,}")),
    ("AWS access key", re.compile("AK" + r"IA[0-9A-Z]{16}")),
    ("API key prefix", re.compile("sk-" + r"[A-Za-z0-9_-]{24,}")),
    ("PEM private key", re.compile("-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----")),
]


def list_repo_files() -> list[Path]:
    proc = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    items = [p for p in proc.stdout.decode("utf-8").split("\0") if p]
    return sorted(ROOT / p for p in items if (ROOT / p).is_file())


def strip_inline_md(text: str) -> str:
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    return text.replace("`", "")


def github_slug(heading: str) -> str:
    cleaned = strip_inline_md(heading).strip().lower()
    out: list[str] = []
    for ch in cleaned:
        cat = unicodedata.category(ch)
        if ch in (" ", "-", "_") or cat[0] in ("L", "M", "N"):
            out.append("-" if ch == " " else ch)
    return "".join(out)


def extract_anchors(md_text: str) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    fence_char = ""
    for line in md_text.splitlines():
        m_fence = FENCE_RE.match(line)
        if m_fence:
            marker = m_fence.group(1)[0]
            if not in_fence:
                in_fence, fence_char = True, marker
            elif marker == fence_char:
                in_fence = False
            continue
        if in_fence:
            continue
        m_head = HEADING_RE.match(line)
        if m_head:
            slug = github_slug(m_head.group(2))
            if slug in counts:
                counts[slug] += 1
                anchors.add(f"{slug}-{counts[slug]}")
            else:
                counts[slug] = 0
                anchors.add(slug)
    return anchors


def strip_code_for_links(md_text: str) -> list[tuple[int, str]]:
    result: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    for lineno, line in enumerate(md_text.splitlines(), 1):
        m_fence = FENCE_RE.match(line)
        if m_fence:
            marker = m_fence.group(1)[0]
            if not in_fence:
                in_fence, fence_char = True, marker
            elif marker == fence_char:
                in_fence = False
            continue
        if in_fence:
            continue
        no_inline = re.sub(r"`[^`]*`", "", line)
        result.append((lineno, no_inline))
    return result


def validate_yaml_files(yaml_files: list[Path], errors: list[str]) -> str:
    if not yaml_files:
        return "none"
    try:
        import yaml  # type: ignore

        for yf in yaml_files:
            rel = yf.relative_to(ROOT).as_posix()
            try:
                data = yaml.safe_load(yf.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"[yaml] {rel}: parse error: {exc}")
                continue
            if not isinstance(data, dict) or not data:
                errors.append(f"[yaml] {rel}: expected non-empty YAML mapping")
                continue
            if ".github/ISSUE_TEMPLATE/" in rel:
                for key in ("name", "description", "body"):
                    if key not in data:
                        errors.append(f"[yaml] {rel}: missing required Issue Form key '{key}'")
            if ".github/workflows/" in rel:
                if "jobs" not in data or ("on" not in data and True not in data):
                    errors.append(f"[yaml] {rel}: workflow missing 'on' or 'jobs'")
        return "PyYAML"
    except ImportError:
        pass

    ruby = shutil.which("ruby")
    if ruby:
        for yf in yaml_files:
            rel = yf.relative_to(ROOT).as_posix()
            proc = subprocess.run(
                [ruby, "-ryaml", "-e", "YAML.safe_load(File.read(ARGV[0]))", str(yf)],
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                errors.append(f"[yaml] {rel}: ruby YAML error: {proc.stderr.strip()}")
        return "ruby-yaml"

    for yf in yaml_files:
        rel = yf.relative_to(ROOT).as_posix()
        text = yf.read_text(encoding="utf-8")
        if "\t" in text:
            errors.append(f"[yaml] {rel}: tab character found in YAML indentation")
        if not text.strip():
            errors.append(f"[yaml] {rel}: empty YAML file")
    return "structural-fallback"


def main() -> int:
    errors: list[str] = []
    files = list_repo_files()
    md_texts: dict[Path, str] = {}
    anchor_cache: dict[Path, set[str]] = {}
    github_yamls: list[Path] = []

    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        if b"\x00" in raw:
            continue  # binary file

        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"[encoding] {rel}: UTF-8 BOM detected (must be UTF-8 without BOM)")
        if b"\r" in raw:
            errors.append(f"[eol] {rel}: CR/CRLF line ending detected (must be LF only)")

        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"[encoding] {rel}: invalid UTF-8 ({exc})")
            continue

        if rel != SELF_REL:
            for lineno, line in enumerate(text.splitlines(), 1):
                for m in REV_LIST_MERGES_RE.finditer(line):
                    if "--count" not in m.group(1):
                        errors.append(
                            f"[rev-list] {rel}:{lineno}: 'git rev-list --merges' missing '--count'"
                        )
                for label, pattern in SECRET_PATTERNS:
                    if pattern.search(line):
                        errors.append(f"[secret] {rel}:{lineno}: potential {label} matched")

        if path.suffix.lower() == ".md":
            md_texts[path] = text
        if rel.startswith(".github/") and path.suffix.lower() in (".yml", ".yaml"):
            github_yamls.append(path)

    for md_path, text in md_texts.items():
        anchor_cache[md_path] = extract_anchors(text)

    link_count = 0
    anchor_count = 0
    for md_path, text in md_texts.items():
        rel = md_path.relative_to(ROOT).as_posix()
        for lineno, line in strip_code_for_links(text):
            for match in LINK_RE.finditer(line):
                target = match.group(1)
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                    continue
                link_count += 1
                if target.startswith("#"):
                    anchor = unquote(target[1:])
                    anchor_count += 1
                    if anchor not in anchor_cache[md_path]:
                        errors.append(f"[anchor] {rel}:{lineno}: missing heading anchor '#{anchor}'")
                    continue

                path_part, _, frag = target.partition("#")
                resolved = (md_path.parent / unquote(path_part)).resolve()
                if not resolved.exists():
                    errors.append(f"[link] {rel}:{lineno}: broken relative link '{target}'")
                    continue
                if frag and resolved in anchor_cache:
                    anchor = unquote(frag)
                    anchor_count += 1
                    if anchor not in anchor_cache[resolved]:
                        errors.append(
                            f"[anchor] {rel}:{lineno}: missing anchor '#{anchor}' in '{path_part}'"
                        )

    yaml_engine = validate_yaml_files(github_yamls, errors)

    if errors:
        print(f"TIER-0 GUARD FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"TIER-0 GUARD PASSED: files={len(files)} md_links={link_count} "
        f"anchors={anchor_count} github_yaml={len(github_yamls)} ({yaml_engine})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
