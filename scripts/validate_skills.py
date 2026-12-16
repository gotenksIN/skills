#!/usr/bin/env python3
"""Validate OpenCode skill definitions under skills/*/*/SKILL.md."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

KEBAB_CASE_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
KEY_VALUE_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:[ \t]+(.*)|[ \t]*)$")
REF_DEF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*(<[^>]+>|\S+)")
REF_DEF_EMPTY_RE = re.compile(r"^\s*\[[^\]]+\]:\s*$")
REF_DEF_CONT_RE = re.compile(r"^\s*(<[^>]+>|\S+)")
INLINE_CODE_RE = re.compile(r"(`+)([^`]|(?<!`)(?:`(?!`))+(?!`))*?\1")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
BLOCK_SCALAR_RE = re.compile(r"^([|>][+-]?)(?:[ \t]+#.*)?$")
MD_ESCAPE_RE = re.compile(r"\\([!\"#$%&'()*+,\-./:;<=>?@\[\\\]^_`{|}~])")
UNSUPPORTED_SCALAR_PREFIXES = ("[", "{", "&", "*", "!", "%", "@", "`")
UNSUPPORTED_INDICATOR_RE = re.compile(r"^[-?:](?:[ \t]|$)")
YAML_NULL_LITERALS = {"null", "Null", "NULL", "~"}
YAML_TRUE_LITERALS = {"true", "True", "TRUE"}
YAML_FALSE_LITERALS = {"false", "False", "FALSE"}
YAML_INT_RE = re.compile(r"^(?:[-+]?(?:0|[1-9][0-9]*)|0o[0-7]+|0x[0-9a-fA-F]+)$")
YAML_FLOAT_RE = re.compile(
    r"^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$"
)


class YamlNumber:
    """Sentinel for unquoted YAML numeric scalars without invoking int()/float() conversion."""

    def __init__(self, raw: str) -> None:
        self.raw = raw

    def __repr__(self) -> str:
        return self.raw


YAML_SIMPLE_ESCAPES = {
    "0": "\x00",
    "a": "\a",
    "b": "\b",
    "t": "\t",
    "\t": "\t",
    "n": "\n",
    "v": "\v",
    "f": "\f",
    "r": "\r",
    "e": "\x1b",
    " ": " ",
    '"': '"',
    "/": "/",
    "\\": "\\",
    "N": "\u0085",
    "_": "\u00a0",
    "L": "\u2028",
    "P": "\u2029",
}
YAML_HEX_ESCAPES = {"x": 2, "u": 4, "U": 8}


def strip_unquoted_comment(value: str) -> str:
    """Remove an unquoted YAML inline comment (' # ...' or leading '#')."""
    if value.startswith("#"):
        return ""
    for idx, ch in enumerate(value):
        if ch == "#" and idx > 0 and value[idx - 1] in {" ", "\t"}:
            return value[:idx].rstrip()
    return value.rstrip()


def parse_quoted_scalar(raw_value: str, line_no: int) -> tuple[str | None, str | None]:
    """Parse a single- or double-quoted YAML scalar, rejecting invalid escapes or trailing junk."""
    quote = raw_value[0]
    chars: list[str] = []
    idx = 1
    closed = False

    while idx < len(raw_value):
        ch = raw_value[idx]
        if quote == '"' and ch == "\\":
            if idx + 1 >= len(raw_value):
                return None, f"Line {line_no}: unterminated escape in double-quoted scalar."
            esc = raw_value[idx + 1]
            if esc in YAML_SIMPLE_ESCAPES:
                chars.append(YAML_SIMPLE_ESCAPES[esc])
                idx += 2
                continue
            if esc in YAML_HEX_ESCAPES:
                width = YAML_HEX_ESCAPES[esc]
                hex_part = raw_value[idx + 2 : idx + 2 + width]
                if len(hex_part) != width or not all(
                    c in "0123456789abcdefABCDEF" for c in hex_part
                ):
                    return (
                        None,
                        f"Line {line_no}: invalid \\{esc} escape sequence in double-quoted scalar.",
                    )
                code_point = int(hex_part, 16)
                if code_point > 0x10FFFF or 0xD800 <= code_point <= 0xDFFF:
                    return (
                        None,
                        f"Line {line_no}: invalid Unicode code point \\{esc}{hex_part} "
                        "in double-quoted scalar.",
                    )
                chars.append(chr(code_point))
                idx += 2 + width
                continue
            return (
                None,
                f"Line {line_no}: invalid escape sequence '\\{esc}' in double-quoted scalar.",
            )
        if quote == "'" and ch == "'" and idx + 1 < len(raw_value) and raw_value[idx + 1] == "'":
            chars.append("'")
            idx += 2
            continue
        if ch == quote:
            closed = True
            idx += 1
            break
        chars.append(ch)
        idx += 1

    if not closed:
        return None, f"Line {line_no}: unterminated {quote}-quoted scalar."

    trailing = raw_value[idx:].strip()
    if trailing and not trailing.startswith("#"):
        return (
            None,
            f"Line {line_no}: unexpected trailing content after closing quote: {trailing!r}",
        )

    return "".join(chars), None


def parse_frontmatter(
    text: str,
) -> tuple[dict[str, str | bool | YamlNumber | None], str, list[str]]:
    """Extract and strictly parse a flat YAML frontmatter block."""
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["Missing opening '---' YAML frontmatter delimiter."]

    end_index: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_index = idx
            break

    if end_index is None:
        return {}, text, ["Missing closing '---' YAML frontmatter delimiter."]

    fm_lines = lines[1:end_index]
    body = "\n".join(lines[end_index + 1 :])
    data: dict[str, str | bool | YamlNumber | None] = {}

    idx = 0
    while idx < len(fm_lines):
        raw_line = fm_lines[idx]
        line_no = idx + 2
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            idx += 1
            continue

        if raw_line[0] in {" ", "\t"}:
            errors.append(f"Line {line_no}: unexpected indentation in frontmatter: {raw_line!r}")
            idx += 1
            continue

        match = KEY_VALUE_RE.match(raw_line)
        if not match:
            errors.append(f"Line {line_no}: malformed frontmatter entry: {raw_line!r}")
            idx += 1
            continue

        key = match.group(1)
        if key in data:
            errors.append(f"Line {line_no}: duplicate frontmatter key {key!r}")

        raw_value = (match.group(2) or "").strip()

        if BLOCK_SCALAR_RE.match(raw_value):
            block_lines: list[str] = []
            idx += 1
            while idx < len(fm_lines):
                next_line = fm_lines[idx]
                if next_line.startswith((" ", "\t")) or not next_line.strip():
                    block_lines.append(next_line.strip())
                    idx += 1
                else:
                    break
            data[key] = " ".join(part for part in block_lines if part).strip()
            continue

        if raw_value.startswith(('"', "'")):
            parsed, err = parse_quoted_scalar(raw_value, line_no)
            if err:
                errors.append(err)
            elif parsed is not None:
                data[key] = parsed
            idx += 1
            continue

        cleaned = strip_unquoted_comment(raw_value)
        if cleaned.startswith(UNSUPPORTED_SCALAR_PREFIXES) or UNSUPPORTED_INDICATOR_RE.match(
            cleaned
        ):
            errors.append(
                f"Line {line_no}: unsupported YAML scalar syntax for {key!r}: {cleaned!r}"
            )
            idx += 1
            continue

        if ": " in cleaned or ":\t" in cleaned or cleaned.endswith(":"):
            errors.append(
                f"Line {line_no}: unquoted plain scalar for {key!r} "
                f"contains mapping separator ':': {cleaned!r}"
            )
            idx += 1
            continue

        if cleaned in YAML_TRUE_LITERALS:
            data[key] = True
        elif cleaned in YAML_FALSE_LITERALS:
            data[key] = False
        elif cleaned in YAML_NULL_LITERALS:
            data[key] = None
        elif YAML_INT_RE.match(cleaned) or YAML_FLOAT_RE.match(cleaned):
            data[key] = YamlNumber(cleaned)
        else:
            data[key] = cleaned
        idx += 1

    return data, body, errors


def iter_non_code_lines(body: str) -> list[tuple[int, str]]:
    """Return body lines outside fenced code blocks, replacing inline code spans with 'CODE'."""
    result: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line_no, line in enumerate(body.splitlines(), start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
                continue

        if not in_fence:
            result.append((line_no, INLINE_CODE_RE.sub("CODE", line)))

    return result


def extract_inline_link_targets(line: str) -> list[str]:
    """Extract destinations from Markdown inline links [text](dest) with balanced parens."""
    targets: list[str] = []
    idx = 0
    length = len(line)

    while idx < length:
        if line[idx] == "[" and (idx == 0 or line[idx - 1] != "!"):
            close_bracket = line.find("]", idx + 1)
            if (
                close_bracket != -1
                and close_bracket + 1 < length
                and line[close_bracket + 1] == "("
            ):
                pos = close_bracket + 2
                while pos < length and line[pos] in {" ", "\t"}:
                    pos += 1
                if pos < length and line[pos] == "<":
                    end_angle = line.find(">", pos + 1)
                    if end_angle != -1:
                        targets.append(line[pos + 1 : end_angle].strip())
                        close_paren = line.find(")", end_angle + 1)
                        idx = close_paren + 1 if close_paren != -1 else end_angle + 1
                        continue
                depth = 1
                start = pos
                while pos < length and depth > 0:
                    ch = line[pos]
                    if ch == "\\":
                        pos += 2
                        continue
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                        if depth == 0:
                            break
                    pos += 1
                if depth == 0:
                    raw_dest = line[start:pos].strip()
                    if raw_dest:
                        targets.append(raw_dest.split()[0])
                    idx = pos + 1
                    continue
        idx += 1

    return targets


def normalize_link_target(target: str) -> str:
    """Unescape Markdown punctuation escapes and URL-decode a relative link path."""
    unescaped = MD_ESCAPE_RE.sub(r"\1", target)
    stripped = unescaped.split("#", 1)[0].split("?", 1)[0]
    return unquote(stripped)


def validate_links(skill_dir: Path, body: str) -> list[str]:
    """Verify relative Markdown links (inline and reference-style) resolve within skill_dir."""
    errors: list[str] = []
    skill_root = skill_dir.resolve()
    non_code_lines = iter_non_code_lines(body)
    pending_ref_def = False

    for _, line in non_code_lines:
        candidates = extract_inline_link_targets(line)

        if pending_ref_def:
            pending_ref_def = False
            cont_match = REF_DEF_CONT_RE.match(line)
            if cont_match:
                candidates.append(cont_match.group(1).strip("<>"))

        ref_match = REF_DEF_RE.match(line)
        if ref_match:
            candidates.append(ref_match.group(1).strip("<>"))
        elif REF_DEF_EMPTY_RE.match(line):
            pending_ref_def = True

        for target in candidates:
            if not target or target.startswith(("#", "http://", "https://", "mailto:", "/")):
                continue
            target_path = normalize_link_target(target)
            if not target_path:
                continue

            resolved = (skill_root / target_path).resolve()
            if not resolved.is_relative_to(skill_root):
                errors.append(f"Relative link escapes skill directory: {target!r}")
            elif not resolved.is_file():
                errors.append(f"Relative link target does not exist: {target!r}")

    return errors


def validate_repo(repo_root: Path) -> tuple[int, list[str]]:
    """Validate all skills under skills/*/*/SKILL.md."""
    skills_root = repo_root / "skills"
    skill_files = sorted(skills_root.glob("*/*/SKILL.md")) if skills_root.is_dir() else []
    errors: list[str] = []
    seen_ids: dict[str, Path] = {}

    for skill_file in skill_files:
        rel_path = skill_file.relative_to(repo_root)
        skill_dir = skill_file.parent
        skill_id = skill_dir.name

        if not KEBAB_CASE_RE.match(skill_id):
            errors.append(
                f"{rel_path}: directory name {skill_id!r} must match ^[a-z0-9]+(-[a-z0-9]+)*$"
            )

        if skill_id in seen_ids:
            prev = seen_ids[skill_id].relative_to(repo_root)
            errors.append(f"{rel_path}: duplicate skill ID {skill_id!r} (already in {prev})")
        else:
            seen_ids[skill_id] = skill_file

        text = skill_file.read_text(encoding="utf-8")
        frontmatter, body, fm_errors = parse_frontmatter(text)
        for err in fm_errors:
            errors.append(f"{rel_path}: {err}")

        name = frontmatter.get("name")
        description = frontmatter.get("description")

        if not isinstance(name, str) or not name.strip():
            errors.append(f"{rel_path}: frontmatter requires non-empty string 'name'")
        if not isinstance(description, str) or not description.strip():
            errors.append(f"{rel_path}: frontmatter requires non-empty string 'description'")

        if "disable-model-invocation" in frontmatter:
            raw_dmi = frontmatter["disable-model-invocation"]
            if not isinstance(raw_dmi, bool):
                errors.append(
                    f"{rel_path}: 'disable-model-invocation' must be boolean "
                    f"true or false, got {raw_dmi!r}"
                )

        for err in validate_links(skill_dir, body):
            errors.append(f"{rel_path}: {err}")

    return len(skill_files), errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    count, errors = validate_repo(repo_root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(
            f"Validation failed: {len(errors)} error(s) across {count} skill(s).", file=sys.stderr
        )
        return 1

    print(f"Validated {count} skill(s) with 0 errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
