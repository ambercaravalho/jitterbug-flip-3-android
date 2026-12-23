from __future__ import annotations

from pathlib import Path
import re
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
STRUCTURAL = re.compile(r"^(\s|#|[-*+] |\d+\. |\||>|<|```|---|!\[)")


def markdown_files() -> list[Path]:
    return sorted(
        path
        for path in REPO_ROOT.rglob("*.md")
        if not any(part.startswith(".") for part in path.relative_to(REPO_ROOT).parts)
        or path.relative_to(REPO_ROOT).parts[0] == ".github"
    )


class DocumentationTests(unittest.TestCase):
    def test_local_markdown_links_exist(self) -> None:
        missing: list[str] = []
        for document in markdown_files():
            for target in LINK.findall(document.read_text(encoding="utf-8")):
                if (
                    "://" in target
                    or target.startswith("#")
                    or target.startswith("mailto:")
                ):
                    continue
                path = target.split("#", 1)[0]
                if path and not (document.parent / path).resolve().exists():
                    missing.append(f"{document.relative_to(REPO_ROOT)} -> {target}")
        self.assertEqual(missing, [])

    def test_prose_is_not_hard_wrapped(self) -> None:
        wrapped: list[str] = []
        for document in markdown_files():
            in_fence = False
            previous = ""
            for number, line in enumerate(
                document.read_text(encoding="utf-8").splitlines(), start=1
            ):
                if line.startswith("```"):
                    in_fence = not in_fence
                    previous = ""
                    continue
                if in_fence:
                    continue
                if (
                    line.strip()
                    and previous.strip()
                    and not STRUCTURAL.match(line)
                    and not STRUCTURAL.match(previous)
                ):
                    wrapped.append(f"{document.relative_to(REPO_ROOT)}:{number}")
                previous = line
        self.assertEqual(wrapped, [])


if __name__ == "__main__":
    unittest.main()
