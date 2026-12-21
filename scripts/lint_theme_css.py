#!/usr/bin/env python3
"""Линтер theme.css для ресурс-паков Hassle Workshop (Gameface + визуальная гигиена)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

PACKS: dict[str, tuple[Path, str]] = {
    "bmw-m": (
        REPO_ROOT / "bmw-m" / "assets" / "theme.css",
        "LF",
    ),
    "heartbreak": (
        REPO_ROOT / "heartbreak" / "assets" / "theme.css",
        "LF",
    ),
    "workshop-style": (
        REPO_ROOT / "workshop-style" / "assets" / "theme.css",
        "CRLF",
    ),
    "yellow-black": (
        REPO_ROOT / "yellow-black" / "assets" / "theme.css",
        "LF",
    ),
}

GAMEFACE_FORBIDDEN: list[tuple[str, re.Pattern[str]]] = [
    ("gap", re.compile(r"(?<![a-z-])(?:row-|column-)?gap\s*:", re.IGNORECASE)),
    ("display:grid", re.compile(r"display\s*:\s*(?:inline-)?grid\b", re.IGNORECASE)),
    ("display:contents", re.compile(r"display\s*:\s*contents\b", re.IGNORECASE)),
    ("margin:auto", re.compile(r"\bmargin(?:-(?:left|right|top|bottom))?\s*:[^;{}]*\bauto\b", re.IGNORECASE)),
    ("inline-flex", re.compile(r"display\s*:\s*inline-flex\b", re.IGNORECASE)),
    ("inline-block", re.compile(r"display\s*:\s*inline-block\b", re.IGNORECASE)),
    ("backdrop-filter", re.compile(r"(?:-webkit-)?backdrop-filter\s*:", re.IGNORECASE)),
    ("clip-path", re.compile(r"(?<![a-z-])clip-path\s*:(?!\s*none\b)", re.IGNORECASE)),
    ("clamp/min/max", re.compile(r"(?<![a-z-])(?:clamp|min|max)\s*\(", re.IGNORECASE)),
    ("font-family:inherit", re.compile(r"font-family\s*:\s*inherit\b", re.IGNORECASE)),
    ("order", re.compile(r"(?<![a-z-])order\s*:", re.IGNORECASE)),
    (":not()", re.compile(r":not\s*\(", re.IGNORECASE)),
]

HEARTBREAK_HEX_RE = re.compile(
    r"#(?:231230|241333|130A1A|1A0E24|0D0712|FF2E88|FF4D99|FF5EA8|FF8DC7|EC4899|F472B6|"
    r"E11D74|E2BED6|FFD1E8|FFF0F7|C59EB8|D7AFC8|FB7185|FDA4AF|C084FC|A855F7|D8B4FE)\b",
    re.IGNORECASE,
)
HEARTBREAK_RGBA_RE = re.compile(
    r"rgba?\(\s*(?:255\s*,\s*46\s*,\s*136|255\s*,\s*128\s*,\s*191|244\s*,\s*63\s*,\s*94|"
    r"251\s*,\s*113\s*,\s*133|192\s*,\s*132\s*,\s*252)\b",
    re.IGNORECASE,
)
WORKSHOP_CYAN_HEX_RE = re.compile(
    r"#(?:00D9E8|2BE3F0|6CEEF7|008C99|009FB0|22D3EE)\b",
    re.IGNORECASE,
)
WORKSHOP_CYAN_RGBA_RE = re.compile(
    r"rgba?\(\s*0\s*,\s*217\s*,\s*232\b",
    re.IGNORECASE,
)

CONTENT_PROP_RE = re.compile(r"(?<![a-z-])content\s*:\s*(\"[^\"]*\"|'[^']*')", re.IGNORECASE)
CSS_HEX_ESCAPE_RE = re.compile(r"\\[0-9a-fA-F]{2,6}")

RADIUS_50_RE = re.compile(r"border-radius\s*:\s*50%\b", re.IGNORECASE)
WIDE_BTN_SEL_RE = re.compile(r"(?:submit|button|btn|action|pay|buy|confirm)", re.IGNORECASE)
ROUND_ICON_SEL_RE = re.compile(
    r"(?:close|icon|circle|paginate|arrow|first-child|last-child|nth-child|reload|toggle|"
    r"avatar|dot|badge|checkbox|radio|switch|tab-icon)",
    re.IGNORECASE,
)

INVERT_FILTER_RE = re.compile(r"brightness\s*\(\s*0\s*\)[^;]*invert\s*\(\s*1\s*\)", re.IGNORECASE)
IMG_SEL_RE = re.compile(r"(?:^|[\s>+~.])img(?:\s*$|\s*:|\[|\.)", re.IGNORECASE)

TITLE_SEL_RE = re.compile(r"(?:title|heading|header)", re.IGNORECASE)
BORDER_LEFT_RE = re.compile(r"border-left\s*:", re.IGNORECASE)
LINEAR_GRAD_RE = re.compile(r"linear-gradient\s*\(", re.IGNORECASE)

BG_NONE_RE = re.compile(r"background-image\s*:\s*none\b", re.IGNORECASE)
ITEM_BG_SEL_RE = re.compile(r"(?:__slot\b|__item\b|-slot\b|-item\b|__icon\b|-icon\b|__image\b|__img\b|product)", re.IGNORECASE)
ITEM_BG_ALLOW_RE = re.compile(r"(?:modal__card-image|controller|close|checkbox|status)", re.IGNORECASE)

FILLED_TITLE_SEL_RE = re.compile(r"(?:__title|__header|-title\b|-header\b|dialog-title__text)", re.IGNORECASE)
FILLED_TITLE_SKIP_RE = re.compile(r"(?:line|icon|badge|tag|btn|button|close|border|::before|::after)", re.IGNORECASE)
BG_PROP_RE = re.compile(r"(?<![a-z-])background(?:-color)?\s*:\s*([^;]+)", re.IGNORECASE)
DARK_BG_RE = re.compile(r"^(?:#[0-2][0-9a-f]{2,7}|rgba?\(\s*(?:[0-3]?\d|4[0-5])\s*,)", re.IGNORECASE)

AUTO_HEIGHT_LIST_SEL_RE = re.compile(
    r"(?:\.auction-lots|\.manage__container|\.accessories-data__content|\.item-store-data__content)\s*$",
    re.IGNORECASE,
)
HEIGHT_AUTO_RE = re.compile(r"(?<![a-z-])height\s*:\s*auto\b", re.IGNORECASE)

CORNER_BLEED_CONTAINER_RE = re.compile(
    r"(?:--container|__container|__content|__modal|\.modal\b|\.trade\b|\.shop\b|\.auctions\b|\.dialog-surface|\.ticket-bg|\.machinist|\.select-container)",
    re.IGNORECASE,
)
CORNER_BLEED_SKIP_RE = re.compile(
    r"(?:hover|active|focus|button|btn|tab|input|checkbox|badge|tag|bar|::before|::after|icon|img|svg|text|title|label)",
    re.IGNORECASE,
)
RADIUS_PX_GE10_RE = re.compile(r"border-radius\s*:[^;{}]*\b(?:1[0-9]|[2-9][0-9]|[1-9][0-9]{2,})px\b", re.IGNORECASE)
DIRECTIONAL_BORDER_RE = re.compile(r"(?<![a-z-])border-(?:top|bottom|left|right)\s*:", re.IGNORECASE)
INSET_SHADOW_RE = re.compile(r"box-shadow\s*:[^;{}]*\binset\b", re.IGNORECASE)
PADDING_BOX_CLIP_RE = re.compile(r"background-clip\s*:\s*padding-box\b", re.IGNORECASE)
OVERFLOW_CLIP_RE = re.compile(r"(?<![a-z-])overflow(?:-[xy])?\s*:\s*(?:hidden|clip)\b", re.IGNORECASE)


@dataclass
class Issue:
    severity: str  # "ERROR" | "WARN"
    code: str
    line: int
    section: str
    detail: str


@dataclass
class CssBlock:
    selector: str
    body: str
    start_line: int
    body_line: int
    section: str


def strip_comments_keep_lines(text: str) -> tuple[str, dict[int, str]]:
    """Заменяет CSS-комментарии на переводы строк, запоминая секции /* ... */."""
    sections: dict[int, str] = {}
    out: list[str] = []
    i = 0
    n = len(text)
    line = 1
    while i < n:
        if text[i] == "/" and i + 1 < n and text[i + 1] == "*":
            end = text.find("*/", i + 2)
            if end == -1:
                comment = text[i:]
                out.append("\n" * comment.count("\n"))
                break
            comment = text[i : end + 2]
            inner = comment[2:-2].strip()
            if inner and "\n" not in inner and len(inner) <= 80:
                sections[line] = inner
            newlines = comment.count("\n")
            out.append("\n" * newlines)
            line += newlines
            i = end + 2
        else:
            ch = text[i]
            if ch == "\n":
                line += 1
            out.append(ch)
            i += 1
    return "".join(out), sections


def section_for_line(sections: dict[int, str], target_line: int) -> str:
    current = "-"
    for ln in sorted(sections):
        if ln <= target_line:
            current = sections[ln]
        else:
            break
    return current


def parse_leaf_blocks(clean_css: str, sections: dict[int, str]) -> list[CssBlock]:
    """Разбирает листовые CSS-блоки (учитывает вложенные @media/@keyframes)."""
    blocks: list[CssBlock] = []
    stack: list[tuple[str, int, int, bool]] = []  # (selector, start_line, body_line, has_child)
    buf: list[str] = []
    buf_start_line: int | None = None
    line = 1
    in_quote: str | None = None

    i = 0
    n = len(clean_css)
    while i < n:
        ch = clean_css[i]
        if in_quote:
            buf.append(ch)
            if ch == "\\" and i + 1 < n:
                buf.append(clean_css[i + 1])
                if clean_css[i + 1] == "\n":
                    line += 1
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
            elif ch == "\n":
                line += 1
            i += 1
            continue

        if ch in ('"', "'"):
            if buf_start_line is None:
                buf_start_line = line
            in_quote = ch
            buf.append(ch)
            i += 1
            continue

        if ch == "{":
            if stack:
                sel, sl, bl, _ = stack[-1]
                stack[-1] = (sel, sl, bl, True)
            header = "".join(buf).strip()
            start_ln = buf_start_line if buf_start_line is not None else line
            stack.append((header, start_ln, line, False))
            buf.clear()
            buf_start_line = None
        elif ch == "}":
            body = "".join(buf).strip()
            buf.clear()
            buf_start_line = None
            if stack:
                sel, sl, bl, has_child = stack.pop()
                if not has_child and sel and not sel.startswith("@"):
                    blocks.append(
                        CssBlock(
                            selector=re.sub(r"\s+", " ", sel),
                            body=body,
                            start_line=sl,
                            body_line=bl,
                            section=section_for_line(sections, sl),
                        )
                    )
        else:
            if ch == "\n":
                line += 1
            elif not ch.isspace() and buf_start_line is None:
                buf_start_line = line
            buf.append(ch)
        i += 1
    return blocks


def lint_pack(name: str, path: Path, expected_eol: str) -> list[Issue]:
    issues: list[Issue] = []
    if not path.is_file():
        return [Issue("ERROR", "missing-file", 1, "-", f"File not found: {path}")]

    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        issues.append(Issue("ERROR", "bom-present", 1, "-", "UTF-8 BOM detected"))
        raw = raw[3:]

    crlf = raw.count(b"\r\n")
    lf_only = raw.replace(b"\r\n", b"").count(b"\n")
    if crlf > 0 and lf_only > 0:
        issues.append(Issue("ERROR", "mixed-eol", 1, "-", f"Mixed line endings: CRLF={crlf}, LF_only={lf_only}"))
    elif expected_eol == "LF" and crlf > 0:
        issues.append(Issue("ERROR", "wrong-eol", 1, "-", f"Expected LF, found CRLF={crlf}"))
    elif expected_eol == "CRLF" and lf_only > 0:
        issues.append(Issue("ERROR", "wrong-eol", 1, "-", f"Expected CRLF, found LF_only={lf_only}"))

    text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
    clean_css, sections = strip_comments_keep_lines(text)
    lines = clean_css.split("\n")

    for ln, line_text in enumerate(lines, 1):
        sec = section_for_line(sections, ln)
        for m in CONTENT_PROP_RE.finditer(line_text):
            val = m.group(1)[1:-1]
            if any(ord(ch) > 127 for ch in val):
                issues.append(Issue("ERROR", "non-ascii-content", ln, sec, f"Non-ASCII content: {m.group(0)}"))
            if CSS_HEX_ESCAPE_RE.search(val):
                issues.append(Issue("ERROR", "css-escape-content", ln, sec, f"CSS escape in content: {m.group(0)}"))

        for code, rx in GAMEFACE_FORBIDDEN:
            if rx.search(line_text):
                issues.append(Issue("ERROR", f"gameface-{code}", ln, sec, line_text.strip()))

        if name == "bmw-m":
            hm = HEARTBREAK_HEX_RE.search(line_text) or HEARTBREAK_RGBA_RE.search(line_text)
            if hm:
                issues.append(Issue("WARN", "foreign-palette", ln, sec, f"Heartbreak color {hm.group(0)}: {line_text.strip()}"))
        elif name == "yellow-black":
            cm = WORKSHOP_CYAN_HEX_RE.search(line_text) or WORKSHOP_CYAN_RGBA_RE.search(line_text)
            if cm:
                issues.append(Issue("WARN", "foreign-palette", ln, sec, f"Workshop cyan color {cm.group(0)}: {line_text.strip()}"))
            hm = HEARTBREAK_HEX_RE.search(line_text) or HEARTBREAK_RGBA_RE.search(line_text)
            if hm:
                issues.append(Issue("WARN", "foreign-palette", ln, sec, f"Heartbreak color {hm.group(0)}: {line_text.strip()}"))

    blocks = parse_leaf_blocks(clean_css, sections)
    for blk in blocks:
        selectors = [s.strip() for s in blk.selector.split(",") if s.strip()]
        if RADIUS_50_RE.search(blk.body):
            bad_sels = [s for s in selectors if WIDE_BTN_SEL_RE.search(s) and not ROUND_ICON_SEL_RE.search(s)]
            if bad_sels:
                issues.append(Issue("WARN", "oval-wide-button", blk.start_line, blk.section, f"border-radius: 50% on {', '.join(bad_sels)}"))

        if INVERT_FILTER_RE.search(blk.body):
            img_sels = [s for s in selectors if IMG_SEL_RE.search(s)]
            if img_sels:
                issues.append(Issue("WARN", "invert-on-img", blk.start_line, blk.section, f"brightness(0) invert(1) on {', '.join(img_sels)}"))

        # Broad non-zero opacity on .controls-button ... img leaks .controls-button-icon_esc-hover over ESC text
        ctrl_img_sels = [
            s for s in selectors
            if "controls-button" in s and re.search(r"\bimg\b", s) and "icon_esc-hover" not in s
        ]
        if ctrl_img_sels:
            op_m = re.search(r"\bopacity\s*:\s*([0-9]*\.?[0-9]+)", blk.body, re.I)
            if op_m and float(op_m.group(1)) > 0:
                issues.append(
                    Issue(
                        "WARN",
                        "controls-img-opacity",
                        blk.start_line,
                        blk.section,
                        f"opacity: {op_m.group(1)} on {', '.join(ctrl_img_sels[:2])} leaks .controls-button-icon_esc-hover over ESC",
                    )
                )

        if BORDER_LEFT_RE.search(blk.body) and LINEAR_GRAD_RE.search(blk.body):
            title_sels = [s for s in selectors if TITLE_SEL_RE.search(s)]
            if title_sels:
                issues.append(Issue("WARN", "ai-banner-title", blk.start_line, blk.section, f"border-left + gradient on {', '.join(title_sels)}"))

        if BG_NONE_RE.search(blk.body):
            bad_item_sels = [s for s in selectors if ITEM_BG_SEL_RE.search(s) and not ITEM_BG_ALLOW_RE.search(s)]
            if bad_item_sels:
                issues.append(Issue("WARN", "inline-bg-override", blk.start_line, blk.section, f"background-image: none on {', '.join(bad_item_sels)}"))

        title_sels = [s for s in selectors if FILLED_TITLE_SEL_RE.search(s) and not FILLED_TITLE_SKIP_RE.search(s)]
        if title_sels:
            for bg_m in BG_PROP_RE.finditer(blk.body):
                bg_val = bg_m.group(1).replace("!important", "").strip()
                low_bg = bg_val.lower()
                if "transparent" in low_bg or low_bg in ("none", "inherit") or DARK_BG_RE.match(low_bg):
                    continue
                issues.append(
                    Issue(
                        "WARN",
                        "filled-title-banner",
                        blk.start_line,
                        blk.section,
                        f"filled background on title ({', '.join(title_sels[:2])}): {bg_val[:60]}",
                    )
                )
                break

        if HEIGHT_AUTO_RE.search(blk.body):
            auto_sels = [s for s in selectors if AUTO_HEIGHT_LIST_SEL_RE.search(s)]
            if auto_sels:
                issues.append(
                    Issue(
                        "WARN",
                        "auto-height-list",
                        blk.start_line,
                        blk.section,
                        f"height: auto on variable-content container ({', '.join(auto_sels[:2])}) may jump on fewer items",
                    )
                )

        if RADIUS_PX_GE10_RE.search(blk.body) and (DIRECTIONAL_BORDER_RE.search(blk.body) or INSET_SHADOW_RE.search(blk.body)):
            if not PADDING_BOX_CLIP_RE.search(blk.body) and not OVERFLOW_CLIP_RE.search(blk.body):
                cb_sels = [s for s in selectors if CORNER_BLEED_CONTAINER_RE.search(s) and not CORNER_BLEED_SKIP_RE.search(s)]
                if cb_sels:
                    issues.append(
                        Issue(
                            "WARN",
                            "corner-bleed-risk",
                            blk.start_line,
                            blk.section,
                            f"r>=10px with directional border or inset shadow lacks background-clip:padding-box/overflow:hidden on {', '.join(cb_sels[:2])}",
                        )
                    )

    return issues


def print_report(results: dict[str, list[Issue]], max_examples: int = 12) -> tuple[int, int]:
    total_err = 0
    total_warn = 0
    for pack, issues in results.items():
        errs = [i for i in issues if i.severity == "ERROR"]
        warns = [i for i in issues if i.severity == "WARN"]
        total_err += len(errs)
        total_warn += len(warns)
        print(f"=== {pack}: {len(errs)} ERROR, {len(warns)} WARN ===")
        by_code: dict[tuple[str, str], list[Issue]] = {}
        for item in issues:
            by_code.setdefault((item.severity, item.code), []).append(item)
        for (sev, code), items in sorted(by_code.items(), key=lambda kv: (0 if kv[0][0] == "ERROR" else 1, -len(kv[1]), kv[0][1])):
            print(f"  [{sev}] {code}: {len(items)}")
            for ex in items[:max_examples]:
                print(f"    L{ex.line} ({ex.section}): {ex.detail[:110]}")
            if len(items) > max_examples:
                print(f"    ... +{len(items) - max_examples} more")
    return total_err, total_warn


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint Hassle resource-pack theme.css files.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--pack", choices=sorted(PACKS), help="Single pack to lint")
    group.add_argument("--all", action="store_true", help="Lint all packs")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings too")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    parser.add_argument("--max-examples", type=int, default=12, help="Max examples per rule in text output")
    args = parser.parse_args()

    selected = list(PACKS) if args.all else [args.pack]
    results = {name: lint_pack(name, *PACKS[name]) for name in selected}

    if args.json:
        payload = {
            name: [item.__dict__ for item in items]
            for name, items in results.items()
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        errs = sum(1 for items in results.values() for i in items if i.severity == "ERROR")
        warns = sum(1 for items in results.values() for i in items if i.severity == "WARN")
    else:
        errs, warns = print_report(results, max_examples=args.max_examples)

    if errs > 0 or (args.strict and warns > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
