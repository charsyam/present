import unittest

from pathlib import Path

from present_marp.cli import _marp_command, _rewrite_local_image_paths
from present_marp.deck import DeckError, normalize_deck, parse_frontmatter


class DeckTests(unittest.TestCase):
    def test_parse_frontmatter(self):
        source = parse_frontmatter(
            """---
title: Demo
author: charsyam
---

# Demo
"""
        )

        self.assertEqual(source.frontmatter["title"], "Demo")
        self.assertEqual(source.frontmatter["author"], "charsyam")
        self.assertIn("# Demo", source.body)

    def test_normalize_injects_locked_frontmatter_and_classes(self):
        normalized = normalize_deck(
            """---
title: Demo
theme: random
---

# Demo

---

# Section

---

## Content

- item
"""
        )

        self.assertIn("theme: present-standard", normalized)
        self.assertNotIn("theme: random", normalized)
        self.assertIn("<!-- _class: title -->", normalized)
        self.assertIn("<!-- _class: section -->", normalized)
        self.assertIn("<!-- _class: content -->", normalized)

    def test_explicit_kind_is_converted_to_marp_class(self):
        normalized = normalize_deck(
            """<!-- kind: quote -->
> hello
"""
        )

        self.assertIn("<!-- _class: quote -->", normalized)
        self.assertNotIn("kind: quote", normalized)

    def test_three_column_kind_is_supported(self):
        normalized = normalize_deck(
            """<!-- kind: three-column -->
## Compare

<div class="columns">
<div>A</div>
<div>B</div>
<div>C</div>
</div>
"""
        )

        self.assertIn("<!-- _class: three-column -->", normalized)

    def test_table_alignment_is_converted_to_class(self):
        normalized = normalize_deck(
            """<!-- kind: content -->
<!-- table: right -->
## Status

| Item | Value |
| :--- | ---: |
| Done | 10 |
"""
        )

        self.assertIn("<!-- _class: content table-right -->", normalized)
        self.assertNotIn("table: right", normalized)

    def test_image_alignment_is_converted_to_class(self):
        normalized = normalize_deck(
            """<!-- kind: image -->
<!-- image: center -->
## Diagram

![Diagram](./diagram.png)
"""
        )

        self.assertIn("<!-- _class: image image-middle -->", normalized)
        self.assertNotIn("image: center", normalized)

    def test_shape_comment_is_converted_to_html(self):
        normalized = normalize_deck(
            """<!-- kind: closing -->
<!-- shape: rect x=116 y=166 w=54 h=6 color=#159a88 -->
<!-- shape: circle x=200 y=160 w=18 h=18 color=var(--rust) -->
# Thanks
"""
        )

        self.assertIn('class="shape shape-rect ', normalized)
        self.assertIn("left: 116px;", normalized)
        self.assertIn("background: #159a88;", normalized)
        self.assertIn('class="shape shape-circle ', normalized)
        self.assertIn("background: var(--rust);", normalized)
        self.assertNotIn("shape: rect", normalized)

    def test_unknown_kind_fails(self):
        with self.assertRaises(DeckError):
            normalize_deck(
                """<!-- kind: unknown -->
# Demo
"""
            )


class CliTests(unittest.TestCase):
    def test_rewrite_local_image_paths_for_build_directory(self):
        rewritten = _rewrite_local_image_paths(
            "![Diagram](./images/diagram.svg)\n![Remote](https://example.com/a.png)\n",
            source_dir=Path("/repo/examples"),
            output_dir=Path("/repo/.present-build"),
        )

        self.assertIn("![Diagram](../examples/images/diagram.svg)", rewritten)
        self.assertIn("![Remote](https://example.com/a.png)", rewritten)

    def test_marp_command_for_pdf(self):
        command = _marp_command(
            "npx marp",
            Path("build/deck.marp.md"),
            Path("dist/deck.pdf"),
            Path("themes/present-standard.css"),
            allow_local_files=True,
            pdf_outlines=True,
            browser="chrome",
            browser_path=None,
            browser_timeout=120,
        )

        self.assertEqual(command[:2], ["npx", "marp"])
        self.assertIn("--pdf", command)
        self.assertIn("--pdf-outlines", command)
        self.assertIn("--allow-local-files", command)
        self.assertIn("--browser", command)
        self.assertIn("chrome", command)
        self.assertIn("--browser-timeout", command)
        self.assertIn("120", command)


if __name__ == "__main__":
    unittest.main()
