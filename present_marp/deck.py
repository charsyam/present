from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re
from typing import Iterable


ALLOWED_KINDS = {
    "title",
    "section",
    "content",
    "two-column",
    "three-column",
    "image",
    "quote",
    "closing",
}

LOCKED_FRONTMATTER = {
    "marp",
    "theme",
    "size",
    "paginate",
    "headingDivider",
}

KIND_PATTERN = re.compile(r"<!--\s*(?:kind|layout|slide)\s*:\s*([A-Za-z0-9_-]+)\s*-->")
CLASS_PATTERN = re.compile(r"<!--\s*_class\s*:\s*([A-Za-z0-9_-]+(?:\s+[A-Za-z0-9_-]+)*)\s*-->")
TABLE_ALIGN_PATTERN = re.compile(r"<!--\s*table\s*:\s*(left|middle|center|right)\s*-->")
IMAGE_ALIGN_PATTERN = re.compile(r"<!--\s*image\s*:\s*(left|middle|center|right|full)\s*-->")
SHAPE_PATTERN = re.compile(r"<!--\s*shape\s*:\s*([^>]*)-->")
SHAPE_VALUE_PATTERN = re.compile(r"^[#%(),.A-Za-z0-9_-]+$")
SHAPE_TYPES = {"rect", "circle"}
SHAPE_KEYS = {
    "x",
    "y",
    "w",
    "h",
    "width",
    "height",
    "color",
    "fill",
    "radius",
    "opacity",
    "z",
}


class DeckError(ValueError):
    """Raised when a deck cannot be normalized deterministically."""


@dataclass(frozen=True)
class DeckSource:
    frontmatter: dict[str, str]
    body: str


def parse_frontmatter(text: str) -> DeckSource:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return DeckSource({}, text.strip() + "\n")

    end = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end = index
            break

    if end is None:
        raise DeckError("front matter starts with '---' but is not closed")

    frontmatter = _parse_simple_yaml(lines[1:end])
    body = "\n".join(lines[end + 1 :]).strip() + "\n"
    return DeckSource(frontmatter, body)


def normalize_deck(
    text: str,
    *,
    theme_name: str = "present-standard",
    size: str = "16:9",
    paginate: bool = True,
) -> str:
    source = parse_frontmatter(text)
    slides = [_normalize_slide(slide, index) for index, slide in enumerate(_split_slides(source.body))]
    if not slides:
        raise DeckError("deck must contain at least one slide")

    frontmatter = _build_frontmatter(
        source.frontmatter,
        theme_name=theme_name,
        size=size,
        paginate=paginate,
    )
    return frontmatter + "\n\n" + "\n\n---\n\n".join(slides).rstrip() + "\n"


def _parse_simple_yaml(lines: Iterable[str]) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise DeckError(f"unsupported front matter line: {raw_line!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        if not key:
            raise DeckError(f"front matter key is empty: {raw_line!r}")
        values[key] = _unquote(value.strip())
    return values


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def _split_slides(body: str) -> list[str]:
    slides: list[list[str]] = [[]]
    for line in body.splitlines():
        if line.strip() == "---":
            slides.append([])
            continue
        slides[-1].append(line)
    return ["\n".join(slide).strip() for slide in slides if "\n".join(slide).strip()]


def _normalize_slide(slide: str, index: int) -> str:
    kind = _explicit_kind(slide) or _existing_class(slide) or _infer_kind(slide, index)
    if kind not in ALLOWED_KINDS:
        allowed = ", ".join(sorted(ALLOWED_KINDS))
        raise DeckError(f"unsupported slide kind '{kind}'. allowed: {allowed}")

    table_align = _table_align(slide)
    image_align = _image_align(slide)
    slide = KIND_PATTERN.sub("", slide, count=1).strip()
    slide = TABLE_ALIGN_PATTERN.sub("", slide, count=1).strip()
    slide = IMAGE_ALIGN_PATTERN.sub("", slide, count=1).strip()
    slide = SHAPE_PATTERN.sub(_shape_html, slide).strip()
    if CLASS_PATTERN.search(slide):
        return slide

    classes = [kind]
    if table_align:
        classes.append(f"table-{table_align}")
    if image_align:
        classes.append(f"image-{image_align}")
    return f"<!-- _class: {' '.join(classes)} -->\n\n{slide}"


def _explicit_kind(slide: str) -> str | None:
    match = KIND_PATTERN.search(slide)
    if match:
        return match.group(1)
    return None


def _existing_class(slide: str) -> str | None:
    match = CLASS_PATTERN.search(slide)
    if not match:
        return None
    return match.group(1).split()[0]


def _table_align(slide: str) -> str | None:
    match = TABLE_ALIGN_PATTERN.search(slide)
    if not match:
        return None
    value = match.group(1)
    if value == "center":
        return "middle"
    return value


def _image_align(slide: str) -> str | None:
    match = IMAGE_ALIGN_PATTERN.search(slide)
    if not match:
        return None
    value = match.group(1)
    if value == "center":
        return "middle"
    return value


def _shape_html(match: re.Match[str]) -> str:
    payload = match.group(1).strip()
    if not payload:
        raise DeckError("shape comment must specify a shape type or attributes")

    tokens = payload.split()
    shape_type = "rect"
    if "=" not in tokens[0]:
        shape_type = tokens.pop(0)
    if shape_type not in SHAPE_TYPES:
        allowed = ", ".join(sorted(SHAPE_TYPES))
        raise DeckError(f"unsupported shape type '{shape_type}'. allowed: {allowed}")

    values: dict[str, str] = {}
    for token in tokens:
        if "=" not in token:
            raise DeckError(f"unsupported shape token: {token!r}")
        key, value = token.split("=", 1)
        if key not in SHAPE_KEYS:
            raise DeckError(f"unsupported shape attribute: {key!r}")
        if not value or not SHAPE_VALUE_PATTERN.match(value):
            raise DeckError(f"unsupported shape value for {key!r}: {value!r}")
        values[key] = value

    x = _shape_length(values.get("x", "0"))
    y = _shape_length(values.get("y", "0"))
    width = _shape_length(values.get("w", values.get("width", "100")))
    height = _shape_length(values.get("h", values.get("height", "100")))
    fill = values.get("color", values.get("fill", "var(--teal)"))
    radius = _shape_length(values.get("radius", "0"))
    opacity = values.get("opacity", "1")
    z_index = values.get("z", "0")
    if shape_type == "circle":
        radius = "999px"

    class_name = f"shape-{hashlib.sha1(payload.encode('utf-8')).hexdigest()[:10]}"
    return (
        "<style>\n"
        f".{class_name} {{ left: {x}; top: {y}; width: {width}; height: {height}; "
        f"background: {fill}; border-radius: {radius}; opacity: {opacity}; z-index: {z_index}; }}\n"
        "</style>\n"
        f'<div class="shape shape-{shape_type} {class_name}"></div>\n\n'
    )


def _shape_length(value: str) -> str:
    if value == "0" or value.endswith(("px", "%", "em", "rem", "vw", "vh")):
        return value
    return f"{value}px"


def _infer_kind(slide: str, index: int) -> str:
    if index == 0:
        return "title"

    meaningful = [
        line.strip()
        for line in slide.splitlines()
        if line.strip() and not line.strip().startswith("<!--")
    ]
    if meaningful and meaningful[0].startswith("# ") and len(meaningful) <= 3:
        return "section"
    return "content"


def _build_frontmatter(
    source: dict[str, str],
    *,
    theme_name: str,
    size: str,
    paginate: bool,
) -> str:
    merged = {key: value for key, value in source.items() if key not in LOCKED_FRONTMATTER}
    locked = {
        "marp": "true",
        "theme": theme_name,
        "size": size,
        "paginate": "true" if paginate else "false",
        "headingDivider": "false",
    }
    lines = ["---"]
    for key, value in {**locked, **merged}.items():
        lines.append(f"{key}: {_format_frontmatter_value(value)}")
    lines.append("---")
    return "\n".join(lines)


def _format_frontmatter_value(value: str) -> str:
    if value in {"true", "false"}:
        return value
    if value == "":
        return '""'
    if any(character in value for character in [":", "#", "{", "}", "[", "]"]):
        escaped = value.replace('"', '\\"')
        return f'"{escaped}"'
    return value
