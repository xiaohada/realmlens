import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import rq  # noqa: E402


class FingerprintTests(unittest.TestCase):
    def test_matches_on_chain_value(self):
        self.assertEqual(
            rq.fingerprint(
                "gno.land/r/demo/counter",
                "g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq",
                80, 70, 90, 100, "solid docs and tests",
            ),
            "7823c165dd4e34895b3573c3fca2f5dcadd25b28f6ec2644151ffe3a7471d534",
        )

    def test_canonical_uses_utf8_byte_length(self):
        self.assertEqual(rq.canonical_field("note", "é"), "note=2:é|")

    def test_fingerprint_changes_with_note(self):
        base = ("gno.land/r/demo/counter", "g1abc", 80, 70, 90, 100)
        self.assertNotEqual(rq.fingerprint(*base, "a"), rq.fingerprint(*base, "b"))

    def test_total_is_weighted_integer(self):
        self.assertEqual(rq.total(80, 70, 90, 100), 87)


class ScanTests(unittest.TestCase):
    def test_empty_repo_scores_zero(self):
        with TemporaryDirectory() as td:
            scores = rq.propose_scores(rq.scan_repo(Path(td)))
        self.assertEqual(scores, {"tests": 0, "docs": 0, "repro": 0, "deployment": 0})

    def test_repo_with_tests_readme_and_ci(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            (root / "gno.land/r/demo/thing").mkdir(parents=True)
            (root / "gno.land/r/demo/thing/thing_test.gno").write_text(
                "func TestA() {}\nfunc TestB() {}\n"
            )
            (root / "gno.land/p/demo/lib").mkdir(parents=True)
            (root / "gno.land/p/demo/lib/lib_test.gno").write_text("func TestC() {}\n")
            (root / ".github/workflows/ci.yml").parent.mkdir(parents=True, exist_ok=True)
            (root / ".github/workflows/ci.yml").write_text("run: gno test ./gno.land/...\n")
            (root / "README.md").write_text(
                "# Thing\n\n```sh\ngno test ./gno.land/...\n```\n\n"
                "deployed at gno.land/r/demo/thing\n\n## Limits\n\nnone\n" + "filler\n" * 80
            )
            ev = rq.scan_repo(root)
            scores = rq.propose_scores(ev)
            self.assertEqual(scores["tests"], 70)  # 3 funcs: no +15 bands for 5/10
            self.assertEqual(scores["docs"], 100)
            self.assertEqual(scores["repro"], 60)
            self.assertEqual(scores["deployment"], 50)

    def test_report_is_readable(self):
        with TemporaryDirectory() as td:
            ev = rq.scan_repo(Path(td))
            report = rq.render_evidence(ev, rq.propose_scores(ev), "gno.land/r/demo/x", "g1abc", "note")
        self.assertIn("proposed total", report)
        self.assertIn("-args", report)
        self.assertIn("reviewer should", report)


if __name__ == "__main__":
    unittest.main()
