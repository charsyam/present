from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

from .deck import DeckError, normalize_deck


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_THEME = PROJECT_ROOT / "themes" / "present-standard.css"
MARKDOWN_IMAGE_PATTERN = re.compile(r"(!\[[^\]]*\]\()([^)]+)(\))")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="present-marp",
        description="Build deterministic Marp slide PDFs from Markdown.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build", help="normalize Markdown and run Marp CLI")
    build.add_argument("source", type=Path, help="source Markdown file")
    build.add_argument("-o", "--output", type=Path, help="output file path, defaults to dist/<name>.pdf")
    build.add_argument("--theme", type=Path, default=DEFAULT_THEME, help="theme CSS path")
    build.add_argument("--theme-name", default="present-standard", help="theme name written to Marp front matter")
    build.add_argument("--size", default="16:9", help="Marp slide size")
    build.add_argument("--no-paginate", action="store_true", help="disable page numbers")
    build.add_argument("--build-dir", type=Path, default=Path(".present-build"), help="normalized Markdown output directory")
    build.add_argument("--normalized-output", type=Path, help="explicit path for normalized Markdown")
    build.add_argument("--marp-bin", default=os.environ.get("MARP_BIN", "marp"), help="Marp command, e.g. 'marp' or 'npx marp'")
    build.add_argument("--allow-local-files", action=argparse.BooleanOptionalAction, default=True)
    build.add_argument("--pdf-outlines", action=argparse.BooleanOptionalAction, default=True)
    build.add_argument("--browser", help="browser kind for PDF/PPTX/image conversion, e.g. chrome, firefox, auto")
    build.add_argument("--browser-path", type=Path, help="path to Chrome, Edge, or Firefox executable")
    build.add_argument("--browser-timeout", type=int, default=60, help="browser operation timeout in seconds")
    build.add_argument("--dry-run", action="store_true", help="write normalized Markdown but do not run Marp")

    args = parser.parse_args(argv)
    if args.command == "build":
        return build_deck(args)
    parser.error("unknown command")
    return 2


def build_deck(args: argparse.Namespace) -> int:
    source = args.source.resolve()
    if not source.exists():
        print(f"source file does not exist: {source}", file=sys.stderr)
        return 1
    if not args.theme.exists():
        print(f"theme file does not exist: {args.theme}", file=sys.stderr)
        return 1

    output = (args.output or Path("dist") / f"{source.stem}.pdf").resolve()
    normalized_output = (
        args.normalized_output.resolve()
        if args.normalized_output
        else (args.build_dir / f"{source.stem}.marp.md").resolve()
    )

    try:
        normalized = normalize_deck(
            source.read_text(encoding="utf-8"),
            theme_name=args.theme_name,
            size=args.size,
            paginate=not args.no_paginate,
        )
        normalized = _rewrite_local_image_paths(
            normalized,
            source_dir=source.parent,
            output_dir=normalized_output.parent,
        )
    except DeckError as error:
        print(f"failed to normalize deck: {error}", file=sys.stderr)
        return 1

    normalized_output.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    normalized_output.write_text(normalized, encoding="utf-8")

    if args.dry_run:
        print(f"normalized Markdown written to {normalized_output}")
        return 0

    command = _marp_command(
        args.marp_bin,
        normalized_output,
        output,
        args.theme.resolve(),
        allow_local_files=args.allow_local_files,
        pdf_outlines=args.pdf_outlines,
        browser=args.browser,
        browser_path=args.browser_path.resolve() if args.browser_path else None,
        browser_timeout=args.browser_timeout,
    )
    executable = command[0]
    if shutil.which(executable) is None:
        print(
            f"Marp CLI command not found: {executable}\n"
            "Install it with 'npm install -g @marp-team/marp-cli' or pass --marp-bin.",
            file=sys.stderr,
        )
        return 1

    completed = subprocess.run(command, text=True, capture_output=True)
    if completed.stdout:
        print(completed.stdout, end="")
    if completed.stderr:
        print(completed.stderr, end="", file=sys.stderr)
    if completed.returncode != 0:
        return completed.returncode

    print(f"output written to {output}")
    print(f"normalized Markdown written to {normalized_output}")
    return 0


def _marp_command(
    marp_bin: str,
    normalized_output: Path,
    output: Path,
    theme: Path,
    *,
    allow_local_files: bool,
    pdf_outlines: bool,
    browser: str | None,
    browser_path: Path | None,
    browser_timeout: int | None,
) -> list[str]:
    command = shlex.split(marp_bin)
    command.extend([str(normalized_output), "-o", str(output), "--theme", str(theme)])

    suffix = output.suffix.lower()
    if suffix == ".pdf":
        command.append("--pdf")
        if pdf_outlines:
            command.append("--pdf-outlines")
    elif suffix == ".pptx":
        command.append("--pptx")

    if allow_local_files:
        command.append("--allow-local-files")
    if browser:
        command.extend(["--browser", browser])
    if browser_path:
        command.extend(["--browser-path", str(browser_path)])
    if browser_timeout:
        command.extend(["--browser-timeout", str(browser_timeout)])
    return command


def _rewrite_local_image_paths(markdown: str, *, source_dir: Path, output_dir: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        prefix, target, suffix = match.groups()
        if _is_external_or_absolute_target(target):
            return match.group(0)
        path, anchor = _split_target_anchor(target)
        rewritten = os.path.relpath((source_dir / path).resolve(), output_dir.resolve())
        return f"{prefix}{Path(rewritten).as_posix()}{anchor}{suffix}"

    return MARKDOWN_IMAGE_PATTERN.sub(replace, markdown)


def _is_external_or_absolute_target(target: str) -> bool:
    return (
        "://" in target
        or target.startswith(("/", "#", "data:"))
        or target.startswith("<")
    )


def _split_target_anchor(target: str) -> tuple[str, str]:
    if "#" not in target:
        return target, ""
    path, anchor = target.split("#", 1)
    return path, f"#{anchor}"
