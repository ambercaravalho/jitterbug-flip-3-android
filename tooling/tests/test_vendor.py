from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
MTKCLIENT = REPO_ROOT / "tooling" / "vendor" / "mtkclient"
MANIFEST = "SHA256SUMS"


def manifest_entries() -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in (MTKCLIENT / MANIFEST).read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        entries[name] = digest
    return entries


class VendoredMtkclientTests(unittest.TestCase):
    def test_files_match_manifest(self) -> None:
        mismatched: list[str] = []
        for name, digest in manifest_entries().items():
            path = MTKCLIENT / name
            if not path.is_file():
                mismatched.append(f"{name}: missing")
            elif sha256(path.read_bytes()).hexdigest() != digest:
                mismatched.append(f"{name}: hash differs")
        self.assertEqual(mismatched, [])

    def test_no_unlisted_files(self) -> None:
        listed = set(manifest_entries()) | {MANIFEST}
        present = {
            path.relative_to(MTKCLIENT).as_posix()
            for path in MTKCLIENT.rglob("*")
            if path.is_file()
            and "__pycache__" not in path.parts
            and path.name != ".DS_Store"
        }
        self.assertEqual(sorted(present - listed), [])


if __name__ == "__main__":
    unittest.main()
